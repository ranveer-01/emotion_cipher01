from flask import Flask, request, jsonify, render_template
from utils.crypto import default_cipher
from utils.emotion import detect_emotions
import os

app = Flask(__name__)

# In-memory key store for demo
KEYS = {'default': default_cipher.key}


@app.route('/')
def index():
    """Serve the front-end HTML."""
    return render_template('index.html')


@app.route('/api/key', methods=['GET'])
def get_key():
    """Return the active encryption key (demo only, not secure)."""
    return jsonify({'key': KEYS['default'].decode('latin1', errors='ignore'),
                    'note': 'demo-key-latin1'})


@app.route('/api/encrypt', methods=['POST'])
def api_encrypt():
    """Encrypt message and detect its emotion signature."""
    data = request.get_json(force=True)
    text = data.get('text', '')
    if not isinstance(text, str):
        return jsonify({'error': 'text must be a string'}), 400

    emotions = detect_emotions(text)
    token = default_cipher.encrypt(text)
    return jsonify({'encrypted': token, 'emotion': emotions})


@app.route('/api/decrypt', methods=['POST'])
def api_decrypt():
    """Decrypt message and re-analyze its emotion."""
    data = request.get_json(force=True)
    token = data.get('encrypted', '')
    if not isinstance(token, str) or not token:
        return jsonify({'error': 'encrypted token required'}), 400
    try:
        text = default_cipher.decrypt(token)
        emotions = detect_emotions(text)
        return jsonify({'text': text, 'emotion': emotions})
    except Exception as e:
        return jsonify({'error': 'decryption failed', 'details': str(e)}), 400


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
 