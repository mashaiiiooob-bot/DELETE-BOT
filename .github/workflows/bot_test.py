import os
import asyncio
from telethon import TelegramClient, events

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
BOT_TOKEN = os.environ["BOT_TOKEN"]
ADMIN_IDS = {
    int(x.strip())
    for x in os.environ["ADMIN_IDS"].split(",")
    if x.strip()
}

bot = TelegramClient("test_bot", API_ID, API_HASH)

@bot.on(events.NewMessage(pattern=r"^/start$"))
async def start(event):
    if event.sender_id not in ADMIN_IDS:
        return

    await event.reply(
        "ربات با موفقیت متصل شد! ✅\n"
        "وضعیت: Online\n"
        "حالت: Test Only"
    )

async def main():
    await bot.start(bot_token=BOT_TOKEN)
    print("Bot connected successfully")
    await bot.run_until_disconnected()

asyncio.run(main())
