import asyncio
import aiohttp
from utils.logger import logger

async def trigger_iot_device(webhook_url, payload):
    """Sends a request to an external IoT device (e.g., ESP32)."""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(webhook_url, json=payload) as resp:
                if resp.status == 200:
                    return True
    except Exception as e:
        logger.error(f"IoT trigger failed: {e}")
    return False
