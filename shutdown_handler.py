import asyncio, signal
from utils.logger import logger
class ShutdownHandler:
    def __init__(self):
        self.event = asyncio.Event()
        signal.signal(signal.SIGTERM, self._handler)
        signal.signal(signal.SIGINT, self._handler)
    def _handler(self, signum, frame):
        logger.info(f"Signal {signum} received. Shutting down...")
        self.event.set()
    async def wait(self):
        await self.event.wait()
shutdown = ShutdownHandler()
