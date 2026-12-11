import asyncio
from utils.logger import logger

class LiveConsole:
    def __init__(self, bot, chat_id, message_id):
        self.bot = bot
        self.chat_id = chat_id
        self.message_id = message_id
        self.is_running = True
        self.logs = []

    def progress_bar(self, current, total):
        percent = int((current / total) * 100) if total else 0
        filled = int(percent / 10)
        bar = "■" * filled + "□" * (10 - filled)
        return f"[{bar}] {percent}%"

    async def update(self, text):
        try:
            await self.bot.edit_message(self.chat_id, self.message_id, text)
        except Exception as e:
            logger.error(f"Live console update failed: {e}")

    async def log(self, entry, current, total):
        self.logs.append(f"• {entry}")
        text = f"🖥 **کنسول زنده**\n\n{self.progress_bar(current, total)}\n\n"
        text += "\n".join(self.logs[-5:])  # Show last 5 logs
        await self.update(text)
