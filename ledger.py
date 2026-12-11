import hashlib
import json
from datetime import datetime
from utils.logger import logger

class TelegramLedger:
    def __init__(self):
        self.last_hash = "0" * 64

    def compute_block_hash(self, block_data):
        """Computes SHA256 of block data."""
        data_str = json.dumps(block_data, sort_keys=True)
        return hashlib.sha256(data_str.encode()).hexdigest()

    def create_block(self, event_type, payload):
        """Creates a block linked to the previous hash."""
        block = {
            "timestamp": datetime.now().isoformat(),
            "event": event_type,
            "payload": payload,
            "prev_hash": self.last_hash
        }
        block_hash = self.compute_block_hash(block)
        block["hash"] = block_hash
        self.last_hash = block_hash
        return block

    def verify_chain(self, blocks):
        """Verifies the integrity of the block chain."""
        for i in range(1, len(blocks)):
            current = blocks[i]
            previous = blocks[i-1]
            
            # Check prev_hash link
            if current.get("prev_hash") != previous.get("hash"):
                return False, f"Broken link at block {i}"
                
            # Recompute hash
            block_copy = {k: v for k, v in current.items() if k != "hash"}
            expected_hash = self.compute_block_hash(block_copy)
            if current.get("hash") != expected_hash:
                return False, f"Tampered block {i}"
                
        return True, "Chain is valid."

ledger = TelegramLedger()
