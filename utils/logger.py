import logging, sys, os
def setup_logger(name="tg-wipe-bot"):
    level = os.environ.get("LOG_LEVEL", "INFO").upper()
    logger = logging.getLogger(name)
    if logger.hasHandlers(): return logger
    logger.setLevel(getattr(logging, level, logging.INFO))
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(logging.Formatter('%(asctime)s | %(levelname)-8s | %(message)s'))
    logger.addHandler(h)
    return logger
logger = setup_logger()
