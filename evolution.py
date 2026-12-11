import asyncio
import json
from file_system import FileSystemAgent
from telegram_os import execute_code, EXEC_CONTEXT
from utils.logger import logger

async def evolve_bot(uid, intent):
    """
    Intent: e.g. 'add a feature to count messages'
    This function will ask the Telegram OS to generate code and patch it.
    """
    fs = FileSystemAgent()
    
    # Step 1: Ask the in-chat Python REPL to generate code
    prompt = f"""
    Write a Python function named `new_feature` that does the following: {intent}
    Return ONLY the code, no markdown, no explanations.
    """
    
    # In a real implementation, we would call an LLM API here.
    # For now, we simulate by writing a simple patch.
    generated_code = f"""
async def new_feature(event):
    logger.info(f"New feature triggered: {intent}")
    await event.reply("✨ قابلیت جدید توسط ربات فعال شد!")
"""
    
    # Step 2: Save to a new file
    filename = f"evolved_{uid}.py"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(generated_code)
        
    logger.info(f"Evolution generated {filename}")
    return filename, generated_code
