import os
import traceback
from utils.logger import logger

async def send_alert(bot, error_msg, tb=None):
    admin_id = int(os.environ.get("ADMIN_ID", "0"))
    if not admin_id: return
    
    text = f"🚨 **خطا در ربات** 🚨\n\n{str(error_msg)[:300]}"
    if tb:
        text += f"\n\n`{tb[:500]}`"
        
    try:
        await bot.send_message(admin_id, text)
    except:
        pass
