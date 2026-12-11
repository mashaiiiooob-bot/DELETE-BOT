import hashlib
import math
from utils.logger import logger

CHUNK_SIZE = 3000 # Safe limit for message text (less than 4096)

def shard_data(data: bytes):
    """Splits data into base64-encoded chunks."""
    import base64
    encoded = base64.b64encode(data).decode()
    
    total_chunks = math.ceil(len(encoded) / CHUNK_SIZE)
    chunks = []
    for i in range(total_chunks):
        chunk = encoded[i*CHUNK_SIZE:(i+1)*CHUNK_SIZE]
        checksum = hashlib.sha256(chunk.encode()).hexdigest()[:8]
        chunks.append({
            "id": i,
            "total": total_chunks,
            "data": chunk,
            "checksum": checksum
        })
    return chunks

def reassemble_data(chunks):
    """Reassembles chunks into original data."""
    import base64
    chunks.sort(key=lambda x: x["id"])
    full_b64 = "".join(c["data"] for c in chunks)
    return base64.b64decode(full_b64)
