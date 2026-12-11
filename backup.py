import os
import shutil
import time
from utils.logger import logger
import db

async def create_backup():
    if not os.path.exists(db.DB_PATH): return None
    backup_path = f"backup_{int(time.time())}.db"
    shutil.copy2(db.DB_PATH, backup_path)
    logger.info(f"Database backup created: {backup_path}")
    return backup_path
