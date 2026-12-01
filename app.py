
import os
import json
import urllib.request
import urllib.error

from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": ["https://deepakcr777.github.io"]
        }
    }
)


@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Portfolio contact backend is running"})


@app.route("/api/contact", methods=["POST", "OPTIONS"])
def contact():
    if request.method == "OPTIONS":
        return "", 200

    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    subject = data.get("subject", "").strip()
    message = data.get("message", "").strip()

    if not all([name, email, subject, message]):
        return jsonify({"error": "Please fill in all fields"}), 400

    api_key = os.environ.get("RESEND_API_KEY")
    recipient = os.environ.get("CONTACT_RECIPIENT")
    sender = os.environ.get("FROM_EMAIL", "onboarding@resend.dev")

    if not api_key or not recipient:
        return jsonify({"error": "Email service is not configured"}), 500

    email_data = {
        "from": sender,
        "to": [recipient],
        "reply_to": email,
        "subject": f"Portfolio Contact: {subject}",
        "text": (
            f"Name: {name}\n"
            f"Email: {email}\n"
            f"Subject: {subject}\n\n"
            f"Message:\n{message}"
        )
    }

    payload = json.dumps(email_data).encode("utf-8")

    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=payload,
        
headers={
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "DeepakPortfolio/1.0"
},

        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            result = json.loads(response.read().decode("utf-8"))

        return jsonify({
            "success": True,
            "message": "Message sent successfully"
        }), 200

    except urllib.error.HTTPError as error:
        error_details = error.read().decode("utf-8", errors="replace")
        print("Resend API error:", error.code, error_details)
        return jsonify({"error": "Email could not be sent"}), 502

    except Exception as error:
        print("Email sending error:", str(error))
        return jsonify({"error": "Email service temporarily unavailable"}), 502
