import asyncio
import os
import shutil
from datetime import datetime
from utils.logger import logger
import db

async def backup_loop():
    while True:
        try:
            await asyncio.sleep(3600 * 24) # هر ۲۴ ساعت
            if os.path.exists(db.DB_PATH):
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_path = f"backup_auto_{ts}.db"
                shutil.copy2(db.DB_PATH, backup_path)
                logger.info(f"Auto-backup created: {backup_path}")
                
                # فقط ۵ بکاپ آخر رو نگه دار
                backups = sorted([f for f in os.listdir(".") if f.startswith("backup_auto_")])
                for old in backups[:-5]:
                    os.remove(old)
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Auto-backup failed: {e}")
