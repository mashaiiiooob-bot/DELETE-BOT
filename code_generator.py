import aiohttp
import asyncio
from utils.logger import logger

async def generate_new_feature_code(intent):
    """Uses a free public API to generate Python code."""
    prompt = f"""You are a Python expert. Write a short async function for a Telegram bot (using Telethon) that does: {intent}.
    The function should be named `evolved_task(event)` and should just reply to the event.
    Output ONLY the Python code. No markdown, no explanation.
    """
    
    # Using a free public LLM API for demonstration
    api_url = "https://text.pollinations.ai/" + prompt
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(api_url) as resp:
                if resp.status == 200:
                    code = await resp.text()
                    # Clean up code block markers if present
                    code = code.replace("```python", "").replace("```", "").strip()
                    return code
    except Exception as e:
        logger.error(f"Code generation failed: {e}")
    return None
