import os
import re
import smtplib
from email.message import EmailMessage

from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024  # 16 KB request limit

# Only allow requests from your published portfolio.
CORS(app, resources={r"/api/*": {"origins": [
    "https://deepakcr777.github.io"
]}})

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@app.get("/")
def health():
    return jsonify({"status": "ok", "service": "portfolio-contact-api"})


@app.post("/api/contact")
def contact():
    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    sender_email = str(data.get("email", "")).strip()
    subject = str(data.get("subject", "")).strip()
    message = str(data.get("message", "")).strip()

    if not all([name, sender_email, subject, message]):
        return jsonify({"error": "Please complete all fields."}), 400

    if len(name) > 100 or len(sender_email) > 254 or len(subject) > 150 or len(message) > 5000:
        return jsonify({"error": "One or more fields are too long."}), 400

    if not EMAIL_RE.match(sender_email):
        return jsonify({"error": "Please enter a valid email address."}), 400

    smtp_user = os.environ.get("SMTP_USERNAME")
    smtp_password = os.environ.get("SMTP_APP_PASSWORD")
    recipient = os.environ.get("CONTACT_RECIPIENT", smtp_user)

    if not smtp_user or not smtp_password or not recipient:
        app.logger.error("Email environment variables are not configured.")
        return jsonify({"error": "The contact service is not configured yet."}), 503

    email = EmailMessage()
    email["Subject"] = f"Portfolio contact: {subject}"
    email["From"] = smtp_user
    email["To"] = recipient
    email["Reply-To"] = sender_email
    email.set_content(
        f"New message from your portfolio\n\n"
        f"Name: {name}\n"
        f"Email: {sender_email}\n"
        f"Subject: {subject}\n\n"
        f"Message:\n{message}\n"
    )

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as server:
            server.login(smtp_user, smtp_password)
            server.send_message(email)
    except Exception:
        app.logger.exception("Could not send portfolio contact email.")
        return jsonify({"error": "Message could not be sent right now. Please try again later."}), 502

    return jsonify({"message": "Message sent successfully. Thank you for contacting me!"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
