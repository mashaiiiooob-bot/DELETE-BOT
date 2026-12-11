import asyncio
from telethon.tl.functions.channels import CreateChannelRequest
from utils.logger import logger

async def setup_journal(client, me_id):
    dialogs = await client.get_dialogs()
    for d in dialogs:
        if getattr(d.entity, 'title', '') == "📓 Secret Journal":
            return d.entity
            
    result = await client(CreateChannelRequest(
        title="📓 Secret Journal",
        about="Private one-way journal",
        megagroup=False
    ))
    channel = result.chats[0]
    logger.info(f"Journal created for {me_id}")
    return channel

async def log_to_journal(client, message):
    channel = await setup_journal(client, None)
    await client.send_message(channel, f"[{__import__('datetime').datetime.now()}] {message}")
