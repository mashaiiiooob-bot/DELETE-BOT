import asyncio
from utils.logger import logger

class PriorityTaskQueue:
    def __init__(self):
        # صف با اولویت (عدد کمتر = اولویت بالاتر)
        self.queue = asyncio.PriorityQueue()
        self.running = False

    async def put(self, task, priority=10):
        await self.queue.put((priority, task))

    async def start(self):
        self.running = True
        while self.running:
            priority, task = await self.queue.get()
            try:
                await task()
            except Exception as e:
                logger.error(f"Task failed: {e}")
            finally:
                self.queue.task_done()

    def stop(self):
        self.running = False

queue = PriorityTaskQueue()
