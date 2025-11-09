"""
utils/crypto.py

Encryption utilities for the Emotion Cipher demo.

Behavior:
- Prefer using cryptography.fernet.Fernet when the `cryptography` package is available.
- If `cryptography` is not installed, fall back to a deterministic XOR+base64 scheme
  so the demo remains portable. **This fallback is NOT secure** and must NOT be used
  in production.

Provides:
- generate_key() -> bytes
- Cipher class with encrypt(plaintext: str) -> str and decrypt(token: str) -> str
- default_cipher: a module-level Cipher instance using a generated key
"""

from __future__ import annotations
import base64
import os
from typing import Optional

try:
    from cryptography.fernet import Fernet  # type: ignore
    _HAS_FERNET = True
except Exception:
    _HAS_FERNET = False


def generate_key() -> bytes:
    """Generate a key for encryption."""
    if _HAS_FERNET:
        return Fernet.generate_key()
    return os.urandom(32)


class Cipher:
    """Encryption wrapper using Fernet or XOR fallback."""

    def __init__(self, key: Optional[bytes] = None):
        if key is None:
            key = generate_key()
        self.key = key
        self._use_fernet = _HAS_FERNET and isinstance(key, (bytes, bytearray))
        if self._use_fernet:
            self._fernet = Fernet(self.key)
        else:
            self._fernet = None

    def encrypt(self, plaintext: str) -> str:
        if not isinstance(plaintext, str):
            raise TypeError("plaintext must be a str")
        data = plaintext.encode("utf-8")
        if self._fernet is not None:
            return self._fernet.encrypt(data).decode("utf-8")
        # XOR fallback
        key = self.key
        out = bytearray(data)
        for i in range(len(out)):
            out[i] ^= key[i % len(key)]
        return base64.urlsafe_b64encode(bytes(out)).decode("utf-8")

    def decrypt(self, token: str) -> str:
        if not isinstance(token, str):
            raise TypeError("token must be a str")
        if self._fernet is not None:
            return self._fernet.decrypt(token.encode("utf-8")).decode("utf-8")
        # XOR fallback
        raw = base64.urlsafe_b64decode(token.encode("utf-8"))
        out = bytearray(raw)
        key = self.key
        for i in range(len(out)):
            out[i] ^= key[i % len(key)]
        return bytes(out).decode("utf-8")


# Create a default in-memory cipher (demo only)
DEFAULT_KEY = generate_key()
default_cipher = Cipher(DEFAULT_KEY)


def key_to_display(key: bytes) -> str:
    """Return a safe printable version of a key."""
    if _HAS_FERNET:
        return key.decode("utf-8") if isinstance(key, (bytes, bytearray)) else str(key)
    return key.hex() if isinstance(key, (bytes, bytearray)) else str(key)


# -------------------------------------------------------------------------
# Compatibility helpers for Flask app
# -------------------------------------------------------------------------
def encrypt_text(text: str) -> str:
    """Encrypt text using the default cipher."""
    return default_cipher.encrypt(text)


def decrypt_text(token: str) -> str:
    """Decrypt text using the default cipher."""
    return default_cipher.decrypt(token)


if __name__ == "__main__":
    c = default_cipher
    sample = "Hello, Emotion Cipher!"
    token = c.encrypt(sample)
    recovered = c.decrypt(token)
    print("Sample:", sample)
    print("Token:", token)
    print("Recovered:", recovered)
    assert recovered == sample

