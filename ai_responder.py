import asyncio
import os
import aiohttp
from utils.logger import logger

AUTO_RESPONDERS = {} # {uid: {"target_id": int, "prompt": str}}

async def generate_ai_response(prompt, user_message):
    """Calls a free public AI API for response generation."""
    api_url = "https://text.pollinations.ai/" + user_message
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(api_url) as resp:
                if resp.status == 200:
                    return await resp.text()
    except Exception as e:
        logger.error(f"AI response failed: {e}")
    return "من الان در دسترس نیستم. بعداً جواب می‌دم."
