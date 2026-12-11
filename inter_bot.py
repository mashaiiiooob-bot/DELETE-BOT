import asyncio
from telethon.tl.types import User
from utils.logger import logger

async def discover_bots(client):
    """Finds all bots in dialogs."""
    dialogs = await client.get_dialogs()
    bots = [d.entity for d in dialogs if isinstance(d.entity, User) and d.entity.bot]
    logger.info(f"Discovered {len(bots)} bots.")
    return bots

async def probe_bot(client, bot_username):
    """Sends /start to a bot to see its menu."""
    try:
        await client.send_message(bot_username, "/start")
        await asyncio.sleep(2)
        msgs = await client.get_messages(bot_username, limit=1)
        if msgs:
            return msgs[0].text
    except Exception as e:
        logger.error(f"Probe failed: {e}")
    return None
