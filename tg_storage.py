import os
import shutil
from telethon import TelegramClient
from utils.logger import logger

async def download_session(client, channel_id, filename, local_path):
    try:
        messages = await client.get_messages(channel_id, limit=10)
        for msg in messages:
            if msg.document and msg.document.attributes[0].file_name == filename:
                await msg.download_media(file=local_path)
                logger.info(f"✅ Session downloaded from Telegram: {filename}")
                return True
    except Exception as e:
        logger.error(f"Download failed: {e}")
    return False

async def upload_session(client, channel_id, local_path, filename):
    try:
        await client.send_file(channel_id, local_path, caption=filename)
        logger.info(f"✅ Session uploaded to Telegram: {filename}")
        return True
    except Exception as e:
        logger.error(f"Upload failed: {e}")
    return False
