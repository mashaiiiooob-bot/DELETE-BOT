import struct
import time
from utils.logger import logger

class RawMTProto:
    """Constructs raw MTProto packets."""
    
    def __init__(self):
        self.seq_no = 0

    def create_packet(self, payload: bytes, salt: int = 0) -> bytes:
        """Creates a raw MTProto packet with custom headers."""
        msg_id = int(time.time() * 2**32)
        seq_no = self.seq_no
        self.seq_no += 1
        
        # Header: auth_key_id (8 bytes) + msg_id (8 bytes) + seq_no (4 bytes) + msg_len (4 bytes)
        header = struct.pack("<Q", 0)  # auth_key_id (0 = unencrypted)
        header += struct.pack("<Q", msg_id)
        header += struct.pack("<I", seq_no)
        header += struct.pack("<I", len(payload))
        
        return header + payload

    def parse_packet(self, data: bytes):
        """Parses a raw MTProto packet."""
        if len(data) < 24:
            return None
            
        auth_key_id = struct.unpack("<Q", data[0:8])[0]
        msg_id = struct.unpack("<Q", data[8:16])[0]
        seq_no = struct.unpack("<I", data[16:20])[0]
        msg_len = struct.unpack("<I", data[20:24])[0]
        
        payload = data[24:24+msg_len]
        
        return {
            "auth_key_id": auth_key_id,
            "msg_id": msg_id,
            "seq_no": seq_no,
            "msg_len": msg_len,
            "payload": payload
        }
