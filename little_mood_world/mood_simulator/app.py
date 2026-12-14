from flask import Flask, render_template, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
import os, re, json, secrets, sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY') or secrets.token_urlsafe(32)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    SESSION_COOKIE_SECURE=os.environ.get('COOKIE_SECURE', '0') == '1',
    PERMANENT_SESSION_LIFETIME=timedelta(days=14),
)
DATABASE_URL = os.environ.get('DATABASE_URL', '').strip()
DB_PATH = Path(os.environ.get('DB_PATH', Path(__file__).with_name('mood_history.db')))

class PostgresConnection:
    # Keeps existing SQL question-mark placeholders compatible with PostgreSQL.
    def __init__(self, connection):
        self.connection = connection

    def execute(self, sql, params=()):
        sql = sql.replace('?', '%s')
        is_insert = sql.lstrip().upper().startswith('INSERT INTO')
        if is_insert and ' RETURNING ' not in sql.upper():
            sql = sql.rstrip().rstrip(';') + ' RETURNING id'
        cur = self.connection.cursor(cursor_factory=RealDictCursor)
        cur.execute(sql, params)
        return cur

    def commit(self): self.connection.commit()
    def rollback(self): self.connection.rollback()
    def close(self): self.connection.close()

@contextmanager
def get_db():
    if DATABASE_URL:
        raw = psycopg2.connect(DATABASE_URL, sslmode='require', connect_timeout=10)
        conn = PostgresConnection(raw)
    else:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        raw = sqlite3.connect(DB_PATH, timeout=15)
        raw.row_factory = sqlite3.Row
        raw.execute('PRAGMA foreign_keys = ON')
        conn = raw
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def columns(conn, table):
    if DATABASE_URL:
        rows = conn.execute(
            'SELECT column_name AS name FROM information_schema.columns WHERE table_schema = current_schema() AND table_name = ?',
            (table,),
        ).fetchall()
    else:
        rows = conn.execute(f'PRAGMA table_info({table})').fetchall()
        return {r['name'] for r in rows}
    return {r['name'] for r in rows}

def inserted_id(cursor):
    if not DATABASE_URL:
        return cursor.lastrowid
    row = cursor.fetchone()
    return row['id'] if row else None

def init_db():
    with get_db() as conn:
        if DATABASE_URL:
            conn.execute('''CREATE TABLE IF NOT EXISTS users (
                id BIGSERIAL PRIMARY KEY, username TEXT NOT NULL UNIQUE,
                display_name TEXT NOT NULL, password_hash TEXT NOT NULL, created_at TEXT NOT NULL)''')
            conn.execute('''CREATE TABLE IF NOT EXISTS profiles (
                id BIGSERIAL PRIMARY KEY, owner_id BIGINT REFERENCES users(id) ON DELETE CASCADE,
                name TEXT NOT NULL, gender TEXT NOT NULL, created_at TEXT NOT NULL)''')
            conn.execute('''CREATE TABLE IF NOT EXISTS mood_history (
                id BIGSERIAL PRIMARY KEY, profile_id BIGINT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
                mood TEXT NOT NULL, energy INTEGER NOT NULL, note TEXT, scene TEXT NOT NULL,
                answers TEXT NOT NULL, created_at TEXT NOT NULL, image_url TEXT DEFAULT '',
                quote TEXT DEFAULT '', activity TEXT DEFAULT '', language TEXT DEFAULT 'en')''')
        else:
            conn.execute('''CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL UNIQUE,
                display_name TEXT NOT NULL, password_hash TEXT NOT NULL, created_at TEXT NOT NULL)''')
            conn.execute('''CREATE TABLE IF NOT EXISTS profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT, owner_id INTEGER, name TEXT NOT NULL,
                gender TEXT NOT NULL, created_at TEXT NOT NULL,
                FOREIGN KEY(owner_id) REFERENCES users(id) ON DELETE CASCADE)''')
            conn.execute('''CREATE TABLE IF NOT EXISTS mood_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT, profile_id INTEGER NOT NULL,
                mood TEXT NOT NULL, energy INTEGER NOT NULL, note TEXT, scene TEXT NOT NULL,
                answers TEXT NOT NULL, created_at TEXT NOT NULL, image_url TEXT DEFAULT '',
                quote TEXT DEFAULT '', activity TEXT DEFAULT '', language TEXT DEFAULT 'en',
                FOREIGN KEY(profile_id) REFERENCES profiles(id) ON DELETE CASCADE)''')

        # Safe schema upgrades for databases created by earlier local versions.
        pcols = columns(conn, 'profiles')
        if 'owner_id' not in pcols:
            if DATABASE_URL:
                conn.execute('ALTER TABLE profiles ADD COLUMN owner_id BIGINT REFERENCES users(id) ON DELETE CASCADE')
            else:
                conn.execute('ALTER TABLE profiles ADD COLUMN owner_id INTEGER REFERENCES users(id)')
        hcols = columns(conn, 'mood_history')
        for col in ('image_url', 'quote', 'activity', 'language'):
            if col not in hcols:
                default = "'en'" if col == 'language' else "''"
                conn.execute(f'ALTER TABLE mood_history ADD COLUMN {col} TEXT DEFAULT {default}')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_profiles_owner ON profiles(owner_id)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_history_profile ON mood_history(profile_id)')

init_db()

def current_user_id():
    return session.get('user_id')

def auth_required(fn):
    from functools import wraps
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user_id():
            return jsonify({'error': 'Please log in first.'}), 401
        return fn(*args, **kwargs)
    return wrapper

def owned_profile(conn, profile_id, user_id):
    return conn.execute('SELECT * FROM profiles WHERE id=? AND owner_id=?', (profile_id, user_id)).fetchone()

@app.get('/')
def home():
    return render_template('index.html')

@app.get('/health')
def health():
    return jsonify({'status': 'ok'})

@app.get('/api/me')
def me():
    if not current_user_id(): return jsonify({'logged_in': False})
    with get_db() as conn:
        user = conn.execute('SELECT id, username, display_name FROM users WHERE id=?', (current_user_id(),)).fetchone()
    if not user:
        session.clear(); return jsonify({'logged_in': False})
    return jsonify({'logged_in': True, **dict(user)})

@app.post('/api/register')
def register():
    data = request.get_json(silent=True) or {}
    display = str(data.get('display_name','')).strip()[:50]
    username = str(data.get('username','')).strip().lower()
    password = str(data.get('password',''))
    if not display: return jsonify({'error':'Enter your display name.'}), 400
    if not re.fullmatch(r'[a-z0-9_.-]{3,30}', username):
        return jsonify({'error':'Username must be 3–30 characters: English letters, numbers, dot, _ or -.'}), 400
    if len(password) < 8: return jsonify({'error':'Password must be at least 8 characters.'}), 400
    try:
        with get_db() as conn:
            cur = conn.execute('INSERT INTO users(username,display_name,password_hash,created_at) VALUES(?,?,?,?)',
                (username, display, generate_password_hash(password), datetime.now().strftime('%Y-%m-%d %H:%M')))
            uid = inserted_id(cur)
        session.clear(); session['user_id'] = uid; session.permanent = True
        return jsonify({'ok':True, 'display_name':display, 'username':username}), 201
    except (sqlite3.IntegrityError, psycopg2.IntegrityError):
        return jsonify({'error':'This username is already taken. Try another one.'}), 409

@app.post('/api/login')
def login():
    data = request.get_json(silent=True) or {}
    username = str(data.get('username','')).strip().lower()
    password = str(data.get('password',''))
    with get_db() as conn:
        user = conn.execute('SELECT * FROM users WHERE username=?', (username,)).fetchone()
    if not user or not check_password_hash(user['password_hash'], password):
        return jsonify({'error':'Incorrect username or password.'}), 401
    session.clear(); session['user_id'] = user['id']; session.permanent = True
    return jsonify({'ok':True, 'display_name':user['display_name'], 'username':user['username']})

@app.post('/api/logout')
def logout():
    session.clear()
    return jsonify({'ok':True})

@app.get('/api/profiles')
@auth_required
def profiles():
    with get_db() as conn:
        rows = conn.execute('''SELECT p.id,p.name,p.gender,p.created_at,COUNT(h.id) AS entries_count
            FROM profiles p LEFT JOIN mood_history h ON h.profile_id=p.id
            WHERE p.owner_id=? GROUP BY p.id ORDER BY p.id DESC''', (current_user_id(),)).fetchall()
    return jsonify([dict(r) for r in rows])

@app.post('/api/profiles')
@auth_required
def create_profile():
    data = request.get_json(silent=True) or {}
    name = str(data.get('name','')).strip()[:50]
    gender = str(data.get('gender','')).strip()
    if not name: return jsonify({'error':'Please enter a name.'}), 400
    if gender not in {'girl','boy','not_specified'}: return jsonify({'error':'Choose a valid profile option.'}), 400
    created = datetime.now().strftime('%Y-%m-%d %H:%M')
    with get_db() as conn:
        cur = conn.execute('INSERT INTO profiles(owner_id,name,gender,created_at) VALUES(?,?,?,?)',
                           (current_user_id(),name,gender,created))
        new_id = inserted_id(cur)
        return jsonify({'id':new_id,'name':name,'gender':gender,'created_at':created,'entries_count':0}), 201

@app.delete('/api/profiles/<int:profile_id>')
@auth_required
def delete_profile(profile_id):
    with get_db() as conn:
        conn.execute('DELETE FROM profiles WHERE id=? AND owner_id=?',(profile_id,current_user_id()))
    return jsonify({'ok':True})

@app.get('/api/history/<int:profile_id>')
@auth_required
def history(profile_id):
    with get_db() as conn:
        if not owned_profile(conn, profile_id, current_user_id()): return jsonify({'error':'Profile not found.'}), 404
        rows = conn.execute('''SELECT id,profile_id,mood,energy,note,scene,answers,created_at,
            image_url,quote,activity,language FROM mood_history WHERE profile_id=? ORDER BY id DESC LIMIT 100''',
            (profile_id,)).fetchall()
    return jsonify([dict(r) for r in rows])

@app.post('/api/mood')
@auth_required
def save_mood():
    data = request.get_json(silent=True) or {}
    try: profile_id = int(data.get('profile_id')); energy = max(0,min(100,int(data.get('energy',50))))
    except (TypeError,ValueError): return jsonify({'error':'Choose a profile.'}), 400
    mood = str(data.get('mood','')).strip()
    allowed = {'Happy','Sad','Calm','Anxious','Tired','Excited','Angry','Bored'}
    if mood not in allowed: return jsonify({'error':'Choose a valid mood.'}), 400
    answers = data.get('answers',{})
    if not isinstance(answers,dict): answers={}
    scene = str(data.get('scene','')).strip()[:120]
    note = str(data.get('note','')).strip()[:300]
    image_url = str(data.get('image_url','')).strip()[:1000]
    quote = str(data.get('quote','')).strip()[:500]
    activity = str(data.get('activity','')).strip()[:300]
    language = 'ar' if data.get('language') == 'ar' else 'en'
    if not image_url.startswith('https://'): image_url=''
    created = datetime.now().strftime('%Y-%m-%d %H:%M')
    with get_db() as conn:
        if not owned_profile(conn, profile_id, current_user_id()): return jsonify({'error':'Profile not found.'}), 404
        cur = conn.execute('''INSERT INTO mood_history(profile_id,mood,energy,note,scene,answers,created_at,image_url,quote,activity,language)
            VALUES(?,?,?,?,?,?,?,?,?,?,?)''', (profile_id,mood,energy,note,scene,json.dumps(answers,ensure_ascii=False),created,image_url,quote,activity,language))
        entry_id = inserted_id(cur)
    return jsonify({'ok':True,'id':entry_id,'created_at':created}), 201

@app.delete('/api/history/<int:profile_id>/<int:entry_id>')
@auth_required
def delete_entry(profile_id,entry_id):
    with get_db() as conn:
        if not owned_profile(conn,profile_id,current_user_id()): return jsonify({'error':'Profile not found.'}),404
        conn.execute('DELETE FROM mood_history WHERE id=? AND profile_id=?',(entry_id,profile_id))
    return jsonify({'ok':True})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=False)
