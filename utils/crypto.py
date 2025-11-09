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

Notes:
- Fernet keys are URL-safe base64-encoded 32-byte keys (type: bytes).
- The fallback uses raw random bytes as the key.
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
    """
    Generate a key for encryption.

    - If Fernet is available, returns a Fernet key (base64-encoded bytes).
    - Otherwise returns 32 random bytes for the XOR fallback.
    """
    if _HAS_FERNET:
        return Fernet.generate_key()
    return os.urandom(32)


class Cipher:
    """
    Simple encryption wrapper.

    If cryptography.Fernet is available, uses Fernet for secure symmetric encryption.
    Otherwise uses an XOR-based reversible operation with base64 encoding (demo-only).
    """

    def __init__(self, key: Optional[bytes] = None):
        """
        Initialize the cipher with a key. If key is None, generate one.

        The key type:
          - For Fernet: a base64-encoded byte string (e.g. b'...').
          - For XOR fallback: raw bytes (length is flexible; default generation uses 32 bytes).
        """
        if key is None:
            key = generate_key()
        self.key = key
        self._use_fernet = _HAS_FERNET and isinstance(key, (bytes, bytearray))
        if self._use_fernet:
            # cryptography's Fernet expects a base64-encoded 32-byte key (bytes)
            self._fernet = Fernet(self.key)
        else:
            # XOR fallback will use raw bytes from self.key
            self._fernet = None

    def encrypt(self, plaintext: str) -> str:
        """
        Encrypt a plaintext string and return a string token (utf-8).
        If using Fernet, returns the Fernet token as a UTF-8 string.
        If using fallback, returns a URL-safe base64-encoded string.
        """
        if not isinstance(plaintext, str):
            raise TypeError("plaintext must be a str")
        data = plaintext.encode("utf-8")
        if self._fernet is not None:
            token = self._fernet.encrypt(data)
            return token.decode("utf-8")
        # XOR fallback
        key = self.key
        out = bytearray(data)
        for i in range(len(out)):
            out[i] ^= key[i % len(key)]
        return base64.urlsafe_b64encode(bytes(out)).decode("utf-8")

    def decrypt(self, token: str) -> str:
        """
        Decrypt a token previously returned by encrypt() and return the plaintext string.

        Raises exceptions from underlying libraries on failure.
        """
        if not isinstance(token, str):
            raise TypeError("token must be a str")
        if self._fernet is not None:
            data = self._fernet.decrypt(token.encode("utf-8"))
            return data.decode("utf-8")
        # XOR fallback
        raw = base64.urlsafe_b64decode(token.encode("utf-8"))
        out = bytearray(raw)
        key = self.key
        for i in range(len(out)):
            out[i] ^= key[i % len(key)]
        return bytes(out).decode("utf-8")


# Create a default module-level cipher (in-memory). For demo purposes only.
DEFAULT_KEY = generate_key()
default_cipher = Cipher(DEFAULT_KEY)


# Helper utilities (optional) -------------------------------------------------
def key_to_display(key: bytes) -> str:
    """
    Return a display-safe string for a key. For Fernet keys this is the base64 string.
    For XOR keys this returns a hex string.
    """
    if _HAS_FERNET:
        # Fernet keys are already URL-safe base64
        return key.decode("utf-8") if isinstance(key, (bytes, bytearray)) else str(key)
    return key.hex() if isinstance(key, (bytes, bytearray)) else str(key)


if __name__ == "__main__":
    # Quick smoke test when running the module directly.
    c = default_cipher
    sample = "Hello, Emotion Cipher!"
    token = c.encrypt(sample)
    recovered = c.decrypt(token)
    print("Sample:", sample)
    print("Token:", token)
    print("Recovered:", recovered)
    assert recovered == sample
