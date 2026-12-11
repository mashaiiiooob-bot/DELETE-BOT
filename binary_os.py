import os
import base64
import hashlib
import zlib
from utils.logger import logger

class BinaryOS:
    """Stores and executes binary data via Telegram messages."""
    
    def __init__(self):
        self.chunk_size = 3000  # Characters per message

    def compress_data(self, data: bytes):
        """Compresses data with zlib for efficiency."""
        return zlib.compress(data, level=9)

    def encode_binary(self, data: bytes):
        """Converts bytes to base64 string for safe transport."""
        return base64.b64encode(data).decode('ascii')

    def decode_binary(self, text: str):
        """Converts base64 string back to bytes."""
        return base64.b64decode(text)

    def create_executable_chunks(self, file_data: bytes):
        """Splits a binary file into transportable chunks."""
        compressed = self.compress_data(file_data)
        encoded = self.encode_binary(compressed)
        
        chunks = []
        total_chunks = (len(encoded) + self.chunk_size - 1) // self.chunk_size
        
        for i in range(total_chunks):
            chunk = encoded[i * self.chunk_size : (i + 1) * self.chunk_size]
            chunks.append({
                "chunk_id": i,
                "total": total_chunks,
                "data": chunk,
                "checksum": hashlib.md5(chunk.encode()).hexdigest()[:8]
            })
        return chunks

    def reassemble_executable(self, chunks):
        """Reassembles chunks into original binary data."""
        chunks.sort(key=lambda x: x["chunk_id"])
        
        full_encoded = "".join(c["data"] for c in chunks)
        compressed = self.decode_binary(full_encoded)
        
        # Verify checksums
        for c in chunks:
            expected = hashlib.md5(c["data"].encode()).hexdigest()[:8]
            if c["checksum"] != expected:
                raise ValueError(f"Checksum mismatch at chunk {c['chunk_id']}")
                
        return zlib.decompress(compressed)

binary_os = BinaryOS()
