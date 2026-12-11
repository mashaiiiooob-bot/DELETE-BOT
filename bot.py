import asyncio, os, time, json, random, string
from collections import defaultdict
from aiohttp import web
from telethon import TelegramClient, events, Button
import config, wiper, auth, session_store, db, queue_manager, shutdown_handler
from utils.logger import logger

BOT = TelegramClient("bot_session", config.API_ID, config.API_HASH)
PENDING = {}
RATE_LIMIT = defaultdict(list)

async def is_rate_limited(uid):
    now = time.time()
    RATE_LIMIT[uid] = [t for t in RATE_LIMIT[uid] if now - t < 60]
    if len(RATE_LIMIT[uid]) > 10: return True
    RATE_LIMIT[uid].append(now)
    return False

@BOT.on(events.NewMessage(pattern=r"^/start$"))
async def start(e):
    if await is_rate_limited(e.sender_id): return
    meta = await session_store.get_meta(e.sender_id)
    if meta:
        await e.reply(f"logged in as {meta['name']}\n/inventory | /wipe | /export | /logout")
    else:
        await e.reply("welcome.\n/login <phone>")

@BOT.on(events.NewMessage(pattern=r"^/login(?:\s+(\S+))?$"))
async def login(e):
    if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
    phone = e.pattern_match.group(1)
    if not phone or not phone.startswith("+"): return await e.reply("usage: /login +98...")
    await e.reply("sending code...")
    r = await auth.begin(e.sender_id, phone)
    if not r["ok"]: return await e.reply(f"error: {r['error']}")
    if r.get("already"): return await e.reply(f"already logged in")
    await e.reply("code sent. send /code 12345")

@BOT.on(events.NewMessage(pattern=r"^/code\s+(\S+)$"))
async def code(e):
    if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
    r = await auth.submit_code(e.sender_id, e.pattern_match.group(1))
    if not r["ok"]: return await e.reply(f"error: {r['error']}")
    if r.get("need_password"): return await e.reply("2FA required. send /password <2FA>")
    await e.reply(f"logged in as {r['me'].first_name}")

@BOT.on(events.NewMessage(pattern=r"^/password\s+(.+)$"))
async def password(e):
    if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
    r = await auth.submit_password(e.sender_id, e.pattern_match.group(1))
    if not r["ok"]: return await e.reply(f"error: {r['error']}")
    await e.reply(f"logged in as {r['me'].first_name}")

@BOT.on(events.NewMessage(pattern=r"^/logout$"))
async def logout(e):
    await auth.logout(e.sender_id)
    await e.reply("logged out, session deleted")

@BOT.on(events.NewMessage(pattern=r"^/inventory$"))
async def inventory(e):
    if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    rows = await wiper.inventory(c)
    text = f"total: {len(rows)}\n\n" + "\n".join(f"{r['kind']:10} | {r['id']:<14} | {r['name']}" for r in rows)
    for i in range(0, len(text), 4000): await e.reply(text[i:i+4000])

@BOT.on(events.NewMessage(pattern=r"^/export$"))
async def export_data(e):
    if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    rows = await wiper.inventory(c)
    data = json.dumps(rows, ensure_ascii=False, indent=2)
    await e.reply(file=("inventory.json", data.encode()))

@BOT.on(events.NewMessage(pattern=r"^/wipe$"))
async def wipe_cmd(e):
    if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    code = ''.join(random.choices(string.digits, k=6))
    PENDING[e.sender_id] = {"code": code, "expires": time.time() + 60}
    await e.reply(f"WARNING: Irreversible wipe.\nTo confirm, send `/confirm {code}` within 60 seconds.")

@BOT.on(events.NewMessage(pattern=r"^/confirm\s+(\S+)$"))
async def confirm(e):
    code = e.pattern_match.group(1)
    p = PENDING.get(e.sender_id)
    if not p or p["code"] != code or time.time() > p["expires"]:
        return await e.reply("Invalid or expired code.")
    del PENDING[e.sender_id]
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("session lost")
    me = await c.get_me()
    msg = await e.reply("starting wipe...")
    async def progress(done, total, name, stats):
        await msg.edit(f"{done}/{total} | ok={stats['ok']} | fail={stats['fail']}")
    async def do_wipe():
        stats = await wiper.wipe(c, me.id, progress)
        await msg.edit(f"done. ok={stats['ok']} fail={stats['fail']} blocked={stats['blocked']}")
    await queue_manager.queue.put(do_wipe)

# Healthcheck + Webhook server
async def health(request): return web.Response(text="OK")

async def start_web(port):
    app = web.Application()
    app.router.add_get("/health", health)
    webhook_url = os.environ.get("WEBHOOK_URL")
    if webhook_url:
        handler = BOT.webhook_handler()
        app.router.add_post(f"/{config.BOT_TOKEN}", handler)
        await BOT.set_webhook(webhook_url, max_connections=10)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", port).start()
    logger.info(f"Web server on {port} (webhook={'on' if webhook_url else 'off'})")

async def main():
    await db.init_db()
    asyncio.create_task(queue_manager.queue.start())
    await start_web(int(os.environ.get("PORT", 8080)))
    if not os.environ.get("WEBHOOK_URL"):
        await BOT.start(bot_token=config.BOT_TOKEN)
        asyncio.create_task(BOT.run_until_disconnected())
    await shutdown_handler.shutdown.wait()
    logger.info("Graceful shutdown initiated...")
    queue_manager.queue.stop()
    await BOT.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
