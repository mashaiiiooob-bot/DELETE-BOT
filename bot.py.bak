from dotenv import load_dotenv
load_dotenv()
import asyncio
from telethon import TelegramClient, events, Button
import config, wiper, auth, session_store
BOT = TelegramClient("bot_session", config.API_ID, config.API_HASH)
PENDING = {}
@BOT.on(events.NewMessage(pattern=r"^/start$"))
async def start(e):
    meta = session_store.get_meta(e.sender_id)
    if meta:
        await e.reply(f"logged in as {meta.get('name')} (@{meta.get('username')})\n\n/inventory — list\n/wipe — wipe everything\n/logout — disconnect\n", buttons=[[Button.inline("Inventory", b"inv")]])
    else:
        await e.reply("welcome to tg-wipe-bot\n\nyou must log in with your Telegram account.\n/login <phone> — e.g. `/login +98912...`\n\n⚠ your session is stored locally on the server.")
@BOT.on(events.NewMessage(pattern=r"^/login(?:\s+(\S+))?$"))
async def login(e):
    phone = e.pattern_match.group(1)
    if not phone: return await e.reply("usage: `/login +98...`")
    if not phone.startswith("+"): return await e.reply("phone must start with `+`")
    await e.reply("sending code…")
    r = await auth.begin(e.sender_id, phone)
    if not r["ok"]: return await e.reply(f"error: {r['error']}")
    if r.get("already"): return await e.reply(f"already logged in as {r['me'].first_name}")
    await e.reply("code sent. send it as `/code 12345`")
@BOT.on(events.NewMessage(pattern=r"^/code\s+(\S+)$"))
async def code(e):
    r = await auth.submit_code(e.sender_id, e.pattern_match.group(1))
    if not r["ok"]: return await e.reply(f"error: {r['error']}")
    if r.get("need_password"): return await e.reply("2FA enabled. send `/password <your 2FA>`")
    await e.reply(f"logged in as {r['me'].first_name} (@{r['me'].username})")
@BOT.on(events.NewMessage(pattern=r"^/password\s+(.+)$"))
async def password(e):
    r = await auth.submit_password(e.sender_id, e.pattern_match.group(1))
    if not r["ok"]: return await e.reply(f"error: {r['error']}")
    await e.reply(f"logged in as {r['me'].first_name} (@{r['me'].username})")
@BOT.on(events.NewMessage(pattern=r"^/logout$"))
async def logout(e):
    await auth.logout(e.sender_id); await e.reply("logged out, session deleted")
@BOT.on(events.NewMessage(pattern=r"^/status$"))
async def status(e):
    meta = session_store.get_meta(e.sender_id)
    if not meta: return await e.reply("not logged in — /login")
    await e.reply(f"{meta.get('name')} (@{meta.get('username')}) phone={meta.get('phone')}")
@BOT.on(events.NewMessage(pattern=r"^/inventory$"))
async def inventory(e):
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in — /login")
    rows = await wiper.inventory(c)
    text = f"total: {len(rows)}\n\n" + "\n".join(f"{r['kind']:10} | {r['id']:<14} | {r['name']}" for r in rows)
    for i in range(0, len(text), 4000): await e.reply(text[i:i+4000])
@BOT.on(events.NewMessage(pattern=r"^/wipe$"))
async def wipe_cmd(e):
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in — /login")
    PENDING[e.sender_id] = True
    await e.reply("send `/confirm` to wipe EVERYTHING. irreversible.")
@BOT.on(events.NewMessage(pattern=r"^/confirm$"))
async def confirm(e):
    if not PENDING.pop(e.sender_id, False): return await e.reply("no pending wipe — /wipe first")
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("session lost — /login again")
    me = await c.get_me()
    msg = await e.reply("starting…")
    async def progress(done, total, name, stats):
        await msg.edit(f"{done}/{total} | ok={stats['ok']} fail={stats['fail']} skip={stats['skip']} blocked={stats['blocked']}\n{name[:30]}")
    stats = await wiper.wipe(c, me.id, progress)
    await msg.edit(f"done — ok={stats['ok']} fail={stats['fail']} skip={stats['skip']} blocked={stats['blocked']}")
@BOT.on(events.CallbackQuery)
async def cb(e):
    if e.data == b"inv":
        c = await auth.get_client(e.sender_id)
        if not c: return await e.answer("not logged in", alert=True)
        await e.edit("running inventory…")
        rows = await wiper.inventory(c)
        text = f"total: {len(rows)}\n\n" + "\n".join(f"{r['kind']:10} | {r['id']:<14} | {r['name']}" for r in rows[:50])
        await e.edit(text)
async def main():
    await BOT.start(bot_token=config.BOT_TOKEN)
    print("[+] bot running")
    await BOT.run_until_disconnected()
if __name__ == "__main__":
    asyncio.run(main())
