import asyncio
from utils.logger import logger
class TaskQueue:
    def __init__(self):
        self.queue = asyncio.Queue()
        self.running = False
    async def put(self, task):
        await self.queue.put(task)
    async def start(self):
        self.running = True
        while self.running:
            task = await self.queue.get()
            try:
                await task()
            except Exception as e:
                logger.error(f"Task failed: {e}")
            finally:
                self.queue.task_done()
    def stop(self):
        self.running = False
queue = TaskQueue()
