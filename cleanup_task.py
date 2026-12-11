import asyncio
import os
import time
from utils.logger import logger

async def cleanup_loop():
    """هر ۱۲ ساعت فایل‌های موقت قدیمی‌تر از ۲۴ ساعت را پاک می‌کند."""
    while True:
        try:
            await asyncio.sleep(3600 * 12)
            now = time.time()
            for f in os.listdir("."):
                if f.endswith(".tmp") or f.endswith(".db-wal") or f.endswith(".db-shm") or f.startswith("backup_auto_"):
                    # فقط فایل‌های قدیمی تر از ۱ روز
                    if now - os.path.getmtime(f) > 86400:
                        os.remove(f)
                        logger.info(f"Cleaned up temp file: {f}")
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Cleanup failed: {e}")
