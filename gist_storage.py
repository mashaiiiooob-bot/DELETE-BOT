import os
import base64
import aiohttp
import asyncio
from utils.logger import logger

GIST_ID = os.environ.get("GIST_ID")
GIST_TOKEN = os.environ.get("GIST_TOKEN")
HEADERS = {"Authorization": f"token {GIST_TOKEN}", "Accept": "application/vnd.github.v3+json"}

async def upload_to_gist(files: dict):
    if not GIST_ID or not GIST_TOKEN: return
    payload = {"files": {}}
    for name, path in files.items():
        if os.path.exists(path):
            with open(path, "rb") as f:
                content = base64.b64encode(f.read()).decode()
                payload["files"][name] = {"content": content}
                
    async with aiohttp.ClientSession() as session:
        url = f"https://api.github.com/gists/{GIST_ID}"
        async with session.patch(url, headers=HEADERS, json=payload) as resp:
            if resp.status == 200:
                logger.info("✅ State uploaded to Gist.")
            else:
                logger.error(f"Gist upload failed: {await resp.text()}")

async def download_from_gist(files: dict):
    if not GIST_ID or not GIST_TOKEN: return
    async with aiohttp.ClientSession() as session:
        url = f"https://api.github.com/gists/{GIST_ID}"
        async with session.get(url, headers=HEADERS) as resp:
            if resp.status == 200:
                data = await resp.json()
                for name, path in files.items():
                    if name in data["files"]:
                        content = base64.b64decode(data["files"][name]["content"])
                        with open(path, "wb") as f:
                            f.write(content)
                logger.info("✅ State downloaded from Gist.")
            else:
                logger.warning("No state found in Gist.")

async def sync_loop():
    while True:
        await asyncio.sleep(300)
        await upload_to_gist({"bot.db": "bot.db", "bot_session.session": "bot_session.session"})
