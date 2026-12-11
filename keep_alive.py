import asyncio
from utils.logger import logger
import session_store as store

async def session_keepalive(client, interval_hours=6):
    """Sends a dummy request every X hours to keep the session from being revoked."""
    while True:
        try:
            await asyncio.sleep(interval_hours * 3600)
            await client.get_me()
            logger.info("Session keep-alive ping successful.")
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.warning(f"Keep-alive failed: {e}")
