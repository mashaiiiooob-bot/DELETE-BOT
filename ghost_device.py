import asyncio
import uuid
from telethon.tl.functions.account import UpdateStatusRequest
from utils.logger import logger

DEVICE_POOL = {
    "samsung": {"model": "SM-S918B", "system": "Android 14"},
    "iphone": {"model": "iPhone 15 Pro Max", "system": "iOS 17.2"},
    "xiaomi": {"model": "Xiaomi 14 Pro", "system": "Android 14"}
}

async def set_device_model(client, device_type):
    if device_type not in DEVICE_POOL:
        return False
    
    # Telethon uses device_model during connection, not after.
    # We must reconnect with new parameters.
    # This is a simulation; in real Telethon, we'd need to re-init.
    logger.info(f"Simulating device: {DEVICE_POOL[device_type]}")
    return True

async def force_online(client, status=True):
    try:
        await client(UpdateStatusRequest(offline=not status))
        return True
    except Exception as e:
        logger.error(f"Online status failed: {e}")
        return False
