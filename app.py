"""
Medical Chatbot - Flask Backend
Author: [Your Name]
Description: AI-powered medical symptom checker and health information chatbot.
             For informational purposes only. Not a substitute for professional medical advice.
"""

from flask import Flask, render_template, request, jsonify, session
from chatbot.engine import MedicalChatEngine
import uuid
import logging
from datetime import datetime

# ── App Configuration ──────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = "med_chatbot_secret_2024"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

engine = MedicalChatEngine()

# ── Routes ─────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Render the main chat interface."""
    if "session_id" not in session:
        session["session_id"] = str(uuid.uuid4())
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    """
    Process user message and return chatbot response.
    Request body: { "message": "<user input>" }
    Response:     { "response": "...", "type": "...", "timestamp": "..." }
    """
    data = request.get_json()
    if not data or "message" not in data:
        return jsonify({"error": "Invalid request. 'message' field is required."}), 400

    user_message = data["message"].strip()
    if not user_message:
        return jsonify({"error": "Message cannot be empty."}), 400

    if len(user_message) > 500:
        return jsonify({"error": "Message too long. Please keep it under 500 characters."}), 400

    session_id = session.get("session_id", str(uuid.uuid4()))
    logger.info(f"[Session: {session_id[:8]}] User: {user_message[:80]}")

    result = engine.process(user_message, session_id)

    logger.info(f"[Session: {session_id[:8]}] Bot ({result['type']}): {result['response'][:80]}")

    return jsonify({
        "response": result["response"],
        "type": result["type"],
        "suggestions": result.get("suggestions", []),
        "timestamp": datetime.now().strftime("%I:%M %p")
    })


@app.route("/api/reset", methods=["POST"])
def reset():
    """Reset the conversation context for the current session."""
    session_id = session.get("session_id")
    if session_id:
        engine.reset_session(session_id)
    session["session_id"] = str(uuid.uuid4())
    return jsonify({"status": "Session reset successfully."})


@app.route("/api/health", methods=["GET"])
def health_check():
    """API health check endpoint."""
    return jsonify({
        "status": "healthy",
        "service": "Medical Chatbot API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    })


# ── Entry Point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
