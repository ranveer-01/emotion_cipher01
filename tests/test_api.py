"""
tests/test_api.py

Automated integration tests for the Emotion Cipher web app.
These tests verify that:
1. The /api/encrypt endpoint encrypts text and detects emotions.
2. The /api/decrypt endpoint decrypts the text correctly.
3. The emotion detection (utils/emotion.py) works as expected.

Run these tests by executing:
    python run_tests_runner.py
or directly:
    python tests/test_api.py
"""

from app import app
import utils.emotion as emo


def run_tests():
    """Main test function."""
    client = app.test_client()

    print("🚀 Running Emotion Cipher API Tests...\n")

    # -------------------------------
    # 1️⃣ Test /api/encrypt
    # -------------------------------
    msg = (
        "Feeling ecstatic about joining the new AI research team, "
        "though a bit anxious about the deadlines ahead."
    )

    encrypt_resp = client.post("/api/encrypt", json={"text": msg})
    assert encrypt_resp.status_code == 200, f"Encrypt failed: {encrypt_resp.data}"
    encrypt_data = encrypt_resp.get_json()

    print("✅ Encryption successful!")
    print("   Encrypted token:", encrypt_data["encrypted"][:50] + "...")
    print("   Detected emotion:", encrypt_data["emotion"])

    # -------------------------------
    # 2️⃣ Test /api/decrypt
    # -------------------------------
    token = encrypt_data["encrypted"]
    decrypt_resp = client.post("/api/decrypt", json={"encrypted": token})
    assert decrypt_resp.status_code == 200, f"Decrypt failed: {decrypt_resp.data}"
    decrypt_data = decrypt_resp.get_json()

    assert decrypt_data["text"] == msg, "Decrypted text does not match original!"
    print("✅ Decryption successful!")
    print("   Decrypted text matches original.")
    print("   Emotion re-detected:", decrypt_data["emotion"], "\n")

    # -------------------------------
    # 3️⃣ Test emotion detector directly
    # -------------------------------
    print("🔍 Testing direct emotion detection...")

    test_sentences = {
        "joy": "I am ecstatic and thrilled to see the results!",
        "anxiety": "I feel anxious and nervous about the meeting.",
        "sadness": "I am so sad and down today.",
        "anger": "I am angry and furious about this issue.",
        "fear": "I am scared and worried about what might happen.",
        "surprise": "I was surprised and amazed by the news!",
        "neutral": "I went to the store to buy milk."
    }

    for expected, text in test_sentences.items():
        emotions = emo.detect_emotions(text)
        top_emotion = emotions[0][0]
        print(f"   Text: {text}")
        print(f"   → Detected: {top_emotion} | Expected: {expected}")
        if expected != "neutral":
            assert top_emotion == expected, f"Expected {expected}, got {top_emotion}"
        else:
            assert top_emotion in ("neutral",), "Expected neutral emotion"
    print("\n✅ Emotion detection tests passed.")

    print("\n🎉 ALL TESTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    run_tests()
