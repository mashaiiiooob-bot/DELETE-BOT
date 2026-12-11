import asyncio
from telethon.tl.functions.account import UpdateProfileRequest
from telethon.tl.functions.photos import UploadProfilePhotoRequest
from utils.logger import logger

async def spoof_profile(client, first_name, last_name="", bio="", photo_path=None):
    try:
        await client(UpdateProfileRequest(first_name=first_name, last_name=last_name, about=bio))
        if photo_path:
            file = await client.upload_file(photo_path)
            await client(UploadProfilePhotoRequest(file=file))
        return True
    except Exception as e:
        logger.error(f"Spoofing failed: {e}")
        return False
