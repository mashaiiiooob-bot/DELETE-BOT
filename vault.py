import asyncio
from telethon.tl.functions.channels import CreateChannelRequest, InviteToChannelRequest
from telethon.tl.types import Channel
from utils.logger import logger

async def get_or_create_vault(client, me_id):
    """Finds or creates a private channel named 'My Vault'."""
    dialogs = await client.get_dialogs()
    for d in dialogs:
        if isinstance(d.entity, Channel) and d.entity.title == "🗄 My Vault" and d.entity.creator:
            return d.entity
    
    # Create a new private channel if not found
    result = await client(CreateChannelRequest(
        title="🗄 My Vault",
        about="Private storage for tg-wipe-bot data",
        megagroup=False
    ))
    channel = result.chats[0]
    logger.info(f"Created vault channel for {me_id}")
    return channel

async def save_to_vault(client, me_id, file_path, caption="Backup"):
    """Uploads a file to the user's private vault channel."""
    channel = await get_or_create_vault(client, me_id)
    try:
        await client.send_file(channel, file_path, caption=caption)
        return True
    except Exception as e:
        logger.error(f"Vault upload failed: {e}")
        return False
