import asyncio
from utils.logger import logger

class TrafficControl:
    def __init__(self):
        self.total_requests = 0
        self.max_requests_per_day = 10000
        self.reset_time = asyncio.get_event_loop().time() + 86400

    async def check_limit(self):
        now = asyncio.get_event_loop().time()
        if now > self.reset_time:
            self.total_requests = 0
            self.reset_time = now + 86400
            logger.info("Traffic counter reset.")

        self.total_requests += 1
        if self.total_requests > self.max_requests_per_day:
            logger.warning("Daily traffic limit reached!")
            return False
        return True

traffic = TrafficControl()
