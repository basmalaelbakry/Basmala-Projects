# Little Mood World — free deployment edition

This is the bilingual Flask mood journal. It supports separate user accounts, private profiles and saved mood history. Passwords are stored as hashes. Follow-up questions are rule-based; there is no paid AI API or image-generation API.

## Run locally on Windows
1. Install Python 3.10+.
2. Open this `mood_simulator` folder in VS Code.
3. Run `python -m pip install -r requirements.txt`.
4. Run `python app.py` and open http://127.0.0.1:5000.
5. If `DATABASE_URL` is not set, the app uses a local SQLite file.

## Deploy with free tiers
This setup uses a Render **Free** web service and a Neon **Free** PostgreSQL database. It does not create a paid Render disk or paid service. Free services have usage limits and may sleep when idle; the first request after sleeping can take a little while. Check each provider's current free-tier limits before deployment because providers can change them.

### 1. Create a Neon database
1. Create a free project at https://neon.tech/.
2. Open the project's connection details and copy the PostgreSQL connection string (the pooled or direct connection string is fine for this small app). Keep it private.
3. Do not paste the connection string into GitHub.

### 2. Push this folder to GitHub
Commit and push all files in this folder, including `Procfile`. Do not commit `.env`, database files, or secrets.

### 3. Create the Render service
1. Sign in at https://render.com/ and choose **New + → Web Service**.
2. Connect the GitHub repository `Basmala-Projects`.
3. Set the Root Directory to `little_mood_world_private_bilingual/mood_simulator`.
4. Choose Python as the runtime. Set Build Command to `pip install -r requirements.txt` and Start Command to `gunicorn app:app`.
5. Choose the **Free** instance type.
6. Add environment variables: `DATABASE_URL` (the Neon connection string), `SECRET_KEY` (a long random secret), and `COOKIE_SECURE` with value `1`. Mark secrets as secret/private.
7. Create the service, wait for deployment, then open the `onrender.com` URL.

### 4. Test before sharing
Register a test account, create a profile and save a mood entry. Sign out, register a second test account, and confirm that the second account cannot see the first account's profiles or history. Then return to the first account and confirm its history is still present.

## Important free-tier limitations
- Render Free web services can spin down after inactivity; the next visit may take around a minute to start.
- Free hosting and database plans have quotas, and provider terms/limits can change. No uptime guarantee.
- Neon stores the user data independently from Render, so a Render restart/deploy does not erase the database.
- Image URLs are external hotlinks; an image may stop loading if its host removes or blocks it.
- This is a small learning project, not a security-audited production service. Use unique passwords and keep `DATABASE_URL` and `SECRET_KEY` private.

## Environment variables
- `DATABASE_URL`: Neon PostgreSQL connection string. If absent, SQLite is used locally.
- `SECRET_KEY`: Set a long random value in Render's environment settings and keep it private.
- `COOKIE_SECURE=1`: enables secure session cookies on HTTPS.
