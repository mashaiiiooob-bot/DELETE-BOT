import asyncio
import random
from datetime import datetime
from utils.logger import logger
import memory

async def autonomous_cycle(client, me_id):
    """The agent's main loop: wakes up, checks environment, acts."""
    logger.info(f"Agent cycle started for {me_id}")
    
    # ۱. یادآوری زمان بیداری قبلی
    last_wake = await memory.recall(me_id, "last_wake")
    now = datetime.now().strftime("%H:%M")
    await memory.remember(me_id, "last_wake", now)
    
    # ۲. تصمیم‌گیری
    action = await decide_action(me_id)
    
    if action == "wipe_spam":
        logger.info(f"Agent {me_id} chose to wipe spam.")
        # (Call wiper logic here)
    elif action == "sleep":
        logger.info(f"Agent {me_id} chose to sleep.")
        await asyncio.sleep(3600)
        
async def decide_action(me_id):
    # Simple heuristic: random for now, but can be expanded
    return random.choice(["wipe_spam", "sleep"])
