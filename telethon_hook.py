from telethon import TelegramClient
from utils.logger import logger

class TelethonHook:
    """Monkey-patches Telethon to intercept and modify outgoing packets."""
    
    def __init__(self, client: TelegramClient):
        self.client = client
        self.original_sender = client._sender.send
        
    def hook(self):
        """Hooks the client's send method."""
        async def custom_send(request, ordered=False):
            logger.info(f"📡 Intercepted request: {type(request).__name__}")
            # Here we could modify the request before sending
            return await self.original_sender(request, ordered=ordered)
            
        self.client._sender.send = custom_send
        logger.info("🔧 Telethon hooked.")
