import asyncio
import os
import time
import importlib
from utils.logger import logger
from code_generator import generate_new_feature_code
import db

IDLE_TIMEOUT = 3600 # 1 hour
EVOLUTION_FEATURES = [
    "Translate all incoming messages to English",
    "Filter out messages containing bad words",
    "Send a daily summary of group messages",
    "Auto-respond to messages from specific users",
    "React with a random emoji to every message"
]

class DarwinDaemon:
    def __init__(self, bot, client):
        self.bot = bot
        self.client = client
        self.last_activity = time.time()
        self.running = True

    def update_activity(self):
        self.last_activity = time.time()

    async def run(self):
        logger.info("🧬 Darwinian Daemon Started.")
        while self.running:
            try:
                await asyncio.sleep(60)
                # Check if idle
                if time.time() - self.last_activity > IDLE_TIMEOUT:
                    logger.info("🤖 Bot is idle. Starting evolution cycle...")
                    await self.evolve()
                    self.last_activity = time.time() # Reset timer
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Daemon error: {e}")

    async def evolve(self):
        # Pick a random feature to implement
        import random
        intent = random.choice(EVOLUTION_FEATURES)
        
        logger.info(f"🎯 Target feature: {intent}")
        code = await generate_new_feature_code(intent)
        
        if not code:
            logger.warning("Code generation returned empty.")
            return
            
        filename = f"evolved_{int(time.time())}.py"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(code)
            
        logger.info(f"🧬 Generated {filename}. Appending to bot.py...")
        
        # Attempt to import and register the new module safely
        try:
            module = importlib.import_module(filename.replace(".py", ""))
            if hasattr(module, "evolved_task"):
                # Register the new command dynamically
                import bot
                bot.BOT.add_event_handler(module.evolved_task, bot.events.NewMessage(pattern="/evolved_test"))
                logger.info("✅ Evolution successful! New feature loaded.")
        except Exception as e:
            logger.error(f"❌ Evolution failed: {e}")
            # Rollback: delete the file
            if os.path.exists(filename):
                os.remove(filename)

daemon = None

async def start_daemon(bot, client):
    global daemon
    daemon = DarwinDaemon(bot, client)
    asyncio.create_task(daemon.run())

async def ping_activity():
    if daemon:
        daemon.update_activity()
