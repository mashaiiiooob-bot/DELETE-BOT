import asyncio
import re
from utils.logger import logger

SPY_TARGETS = {} # {user_id: {"group_id": int, "keyword": str, "admin_id": int}}

async def monitor_spy_targets(bot, client, me_id):
    while True:
        try:
            for uid, data in list(SPY_TARGETS.items()):
                if data["admin_id"] != me_id: continue
                # (In a real implementation, we'd use Telethon events, but we simulate here)
                await asyncio.sleep(5)
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Spy loop error: {e}")
