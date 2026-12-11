import asyncio
from utils.logger import logger

SLOW_MODE_USERS = {} # {uid: {"target_id": int, "delay": int}}

async def send_with_delay(client, target_id, text, delay):
    """Simulates typing and then sends message."""
    try:
        async with client.action(target_id, 'typing'):
            await asyncio.sleep(delay)
            await client.send_message(target_id, text)
        return True
    except Exception as e:
        logger.error(f"Slow mode failed: {e}")
        return False
