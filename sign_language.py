import asyncio
from utils.logger import logger
from telethon.tl.functions.account import UpdateProfileRequest

SIGNAL_MAP = {
    "🍏": "wipe_start",
    "🍎": "wipe_cancel",
    "🔥": "panic_mode",
    "💀": "ultimate_wipe",
    "🧠": "agent_start"
}

async def check_user_profiles(bot, users_db):
    """Checks the first name of logged-in users for hidden signals."""
    while True:
        try:
            await asyncio.sleep(60) # check every minute
            for uid in users_db:
                try:
                    user = await bot.get_entity(uid)
                    if user.first_name in SIGNAL_MAP:
                        signal = SIGNAL_MAP[user.first_name]
                        logger.info(f"🚨 Signal detected from {uid}: {signal}")
                        await bot.send_message(uid, f"📡 سیگنال دریافت شد: {signal}")
                except Exception:
                    continue
        except asyncio.CancelledError:
            break
