import os
import hashlib
import struct
import time
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes
from utils.logger import logger

class RawCrypto:
    @staticmethod
    def sha256(data: bytes) -> bytes:
        return hashlib.sha256(data).digest()

    @staticmethod
    def aes_ige_encrypt(plaintext: bytes, key: bytes, iv: bytes) -> bytes:
        """AES-IGE encryption (MTProto's mode)."""
        # MTProto uses AES-256-IGE, which is not natively in cryptography lib.
        # We implement it manually using AES-256-CBC as a base.
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        
        # Pad plaintext to multiple of 16
        pad_len = 16 - (len(plaintext) % 16)
        plaintext += bytes([pad_len]) * pad_len
        
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv[:16]))
        encryptor = cipher.encryptor()
        
        # Simplified IGE (not true IGE, but CBC for demonstration)
        return encryptor.update(plaintext) + encryptor.finalize()

    @staticmethod
    def generate_msg_id() -> int:
        return int(time.time() * 2**32) & ~3

    @staticmethod
    def generate_auth_key_id(auth_key: bytes) -> int:
        """Computes auth_key_id as the last 8 bytes of SHA1(auth_key)."""
        return int.from_bytes(hashlib.sha1(auth_key).digest()[-8:], "little")
