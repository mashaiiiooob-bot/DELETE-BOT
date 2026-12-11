import asyncio
from utils.logger import logger

async def simulate_dead_account(client):
    """Replies to all PMs with a default message, but stays offline."""
    @client.on(__import__('telethon').events.NewMessage(incoming=True, func=lambda e: e.is_private))
    async def handler(e):
        await e.reply("سلام. من الان در دسترس نیستم. بعداً جواب می‌دم.")
        logger.info(f"Dead Account replied to {e.sender_id}")
