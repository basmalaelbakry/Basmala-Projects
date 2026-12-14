# Little Mood World — bilingual, private accounts edition

A small illustrated mood journal built with Python, Flask, SQLite, HTML, CSS and JavaScript.

## Features
- Arabic / English interface switch.
- Account registration and login. Passwords are stored as secure password hashes, not plain text.
- Profiles are private to the signed-in account. Every profile/history API checks account ownership on the server.
- Log out clears the signed-in session and hides private data.
- Adaptive question flow: follow-up questions and a scene/activity choice are selected based on earlier answers. This is rule-based (no AI API or paid account required), not an LLM generating free-form questions.
- Illustrated scenes are selected from a small set of online images based on answers (alone, resting, friends, creative). These are existing images, not uniquely AI-generated.
- History entries save and display their illustration URL, quote, activity, answers, and energy level.
- Local SQLite database; no external database account is needed to run it.

## Run on your computer (Windows)
1. Install Python 3.10 or newer.
2. Extract the ZIP file.
3. Open the extracted `mood_simulator` folder in VS Code.
4. In the VS Code terminal run:

   ```bash
   python -m pip install -r requirements.txt
   python app.py
   ```

5. Open `http://127.0.0.1:5000`.
6. Create an account, then create one or more profiles.

## Sharing with another person
- **If you send the ZIP:** each person runs their own copy on their own computer. Their SQLite database is separate, so their accounts and history are not mixed with yours.
- **If you want to share one public website link:** deploy this app to a Python host with persistent disk/database storage, set a strong random `SECRET_KEY` environment variable, and set `COOKIE_SECURE=1` when HTTPS is enabled. All visitors can register their own account; server-side ownership checks keep profiles and histories separated. Do not use Flask's development server as a public production server. SQLite is suitable for a small demo; for a larger public service use a managed database and production deployment setup.

## Privacy and limitations
- Logging out clears the browser session. Other accounts' profiles are not returned by the API.
- Use a unique password. This is a learning project, not a security-audited service.
- If you publish the app, protect the host and database, use HTTPS, set a strong `SECRET_KEY`, and use a production WSGI server. Never publish your database file or secrets.
- The old local database can contain old profiles with no account owner. Those legacy profiles are intentionally not shown to new accounts. Back it up before replacing or migrating data.
- Images are hot-linked from their original hosts. An image host may remove or block an image, so it may not always load. Review the image sources' terms before redistributing or publishing the app.
- Images are selected from curated existing illustrations; no image-generation service or API key is used.

## Image source note
The initial curated image set uses image URLs from Storybird/ImageKit, Daum, Wix, MintMyStory, Boo, and Easy-Peasy AI. The application stores the selected URL in each history record so the thumbnail can be shown again when the host still serves the image.
