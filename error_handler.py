import asyncio
from utils.logger import logger

async def with_retry(func, *args, retries=3, delay=2, **kwargs):
    for attempt in range(retries):
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            logger.error(f"Attempt {attempt+1} failed: {e}")
            if attempt == retries - 1:
                raise
            await asyncio.sleep(delay * (attempt + 1))
