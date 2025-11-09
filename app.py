from flask import Flask, render_template, request, jsonify
from utils.crypto import encrypt_text, decrypt_text
from utils.emotion import detect_emotions

app = Flask(__name__)

# -------------------------------------------------------------------------
# ROUTES
# -------------------------------------------------------------------------

@app.route("/")
def index():
    """Render the main web interface."""
    return render_template("index.html")

@app.route("/api/encrypt", methods=["POST"])
def api_encrypt():
    """Encrypt text and detect emotions."""
    try:
        data = request.get_json()
        text = data.get("text", "")
        if not text.strip():
            return jsonify({"error": "No text provided"}), 400

        # Perform encryption
        encrypted = encrypt_text(text)

        # Perform emotion detection
        emotions = detect_emotions(text)

        # Log for debugging
        print(f"[ENCRYPT] Text: {text}")
        print(f"          Encrypted: {encrypted[:60]}...")
        print(f"          Emotions: {emotions}")

        return jsonify({
            "encrypted": encrypted,
            "emotion": emotions
        })
    except Exception as e:
        print("Error in /api/encrypt:", e)
        return jsonify({"error": str(e)}), 500


@app.route("/api/decrypt", methods=["POST"])
def api_decrypt():
    """Decrypt text and detect emotions."""
    try:
        data = request.get_json()
        encrypted_text = data.get("encrypted", "")
        if not encrypted_text.strip():
            return jsonify({"error": "No encrypted text provided"}), 400

        # Perform decryption
        decrypted = decrypt_text(encrypted_text)

        # Perform emotion detection on decrypted text
        emotions = detect_emotions(decrypted)

        # Log for debugging
        print(f"[DECRYPT] Encrypted: {encrypted_text[:60]}...")
        print(f"          Decrypted: {decrypted}")
        print(f"          Emotions: {emotions}")

        return jsonify({
            "text": decrypted,
            "emotion": emotions
        })
    except Exception as e:
        print("Error in /api/decrypt:", e)
        return jsonify({"error": str(e)}), 500


# -------------------------------------------------------------------------
# ENTRY POINT
# -------------------------------------------------------------------------
if __name__ == "__main__":
    # Run Flask development server
    app.run(debug=True, host="127.0.0.1", port=5000)
