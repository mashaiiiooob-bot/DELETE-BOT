import asyncio
import struct
import time
from utils.logger import logger
from raw_crypto import RawCrypto

class RawMTProtoClient:
    """A minimal MTProto client that connects directly to Telegram DCs."""
    
    # Telegram DC IPs (production)
    DC_IPS = {
        1: "149.154.175.53",
        2: "149.154.167.51",
        3: "149.154.175.100",
        4: "149.154.167.91",
        5: "91.108.56.130"
    }
    
    def __init__(self, dc_id=2, port=443):
        self.dc_id = dc_id
        self.port = port
        self.reader = None
        self.writer = None
        self.auth_key = None
        self.auth_key_id = 0
        self.seq_no = 0
        self.msg_id = 0

    async def connect(self):
        """Connects to the Telegram DC via TCP."""
        ip = self.DC_IPS.get(self.dc_id, "149.154.167.51")
        logger.info(f"Connecting to DC{self.dc_id} ({ip}:{self.port})...")
        self.reader, self.writer = await asyncio.open_connection(ip, self.port)
        logger.info("Connected.")

    async def send_raw(self, data: bytes):
        if self.writer:
            self.writer.write(data)
            await self.writer.drain()

    async def recv_raw(self, size=4096):
        if self.reader:
            return await self.reader.read(size)
        return b""

    async def disconnect(self):
        if self.writer:
            self.writer.close()
            await self.writer.wait_closed()
            logger.info("Disconnected.")
