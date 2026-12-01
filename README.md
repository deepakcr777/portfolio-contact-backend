# Portfolio Contact Backend

## Deploy to Render
1. Create a new GitHub repository for this backend and upload `app.py`, `requirements.txt`, and `render.yaml`.
2. In Render, create a new **Web Service** and connect that repository.
3. Use the build command `pip install -r requirements.txt` and start command `gunicorn app:app` (Render may detect these from render.yaml).
4. Add these Environment Variables in the Render service:
   - `SMTP_USERNAME`: the Gmail address used to send notifications
   - `SMTP_APP_PASSWORD`: a Google App Password (not your normal Gmail password)
   - `CONTACT_RECIPIENT`: the inbox where you want to receive contact messages
5. Deploy. Open `https://YOUR-SERVICE.onrender.com/`; it should return `{"status":"ok",...}`.
6. Copy the service URL and replace `YOUR-BACKEND-NAME` in the updated `main.js` with your actual Render service name.

## Gmail App Password
Enable 2-Step Verification on the Google account, then create an App Password in Google Account security settings. Use that generated password as `SMTP_APP_PASSWORD`. Never put it in HTML or JavaScript, and never commit it to GitHub.

## Frontend
Replace the existing `initContactForm()` function in `main.js` with the updated function supplied alongside this backend. Commit and push the updated `main.js` to your GitHub Pages repository.
