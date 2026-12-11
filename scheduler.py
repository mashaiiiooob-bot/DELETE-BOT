import asyncio
from datetime import datetime
from utils.logger import logger
import session_store as store
import auth
import wiper

async def run_scheduler():
    while True:
        try:
            await asyncio.sleep(60) # Check every minute
            # اینجا می‌تونیم منطق زمان‌بندی رو اضافه کنیم
            pass
        except asyncio.CancelledError:
            break
