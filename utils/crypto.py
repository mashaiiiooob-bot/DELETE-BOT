import os, base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
class SessionCrypto:
    def __init__(self):
        secret = os.environ.get("SESSION_SECRET")
        if not secret: raise ValueError("SESSION_SECRET env var required")
        kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32,
                         salt=b"tg-wipe-bot-static-salt", iterations=480000)
        self.fernet = Fernet(base64.urlsafe_b64encode(kdf.derive(secret.encode())))
    def encrypt(self, d): return self.fernet.encrypt(d)
    def decrypt(self, d): return self.fernet.decrypt(d)
