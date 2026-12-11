import logging
from logging.handlers import RotatingFileHandler

def setup_file_logging():
    handler = RotatingFileHandler("bot_error.log", maxBytes=5*1024*1024, backupCount=3)
    handler.setLevel(logging.ERROR)
    formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s')
    handler.setFormatter(formatter)
    logging.getLogger("tg-wipe-bot").addHandler(handler)
