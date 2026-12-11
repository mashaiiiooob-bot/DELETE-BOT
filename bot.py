import asyncio
import sys

from dotenv import load_dotenv
from telethon import TelegramClient, events, Button

import config
import wiper

load_dotenv()

ADMIN_IDS = set(getattr(config, "ADMIN_IDS", []) or [])
if not ADMIN_IDS:
    print("[!] set ADMIN_IDS in config.py")
    sys.exit(1)

BOT = TelegramClient("bot_session", config.API_ID, config.API_HASH)

# one global user client (the account being managed)
UC = {"client": None, "me_id": None}


def is_admin(uid):
    return uid in ADMIN_IDS


@BOT.on(events.NewMessage(pattern=r"^/start$"))
async def start(e):
    if not is_admin(e.sender_id):
        return await e.reply("not authorized")
    await e.reply(
        "tg-wipe-bot\n\n"
        "/inventory — list all dialogs\n"
        "/wipe — request deletion (requires /confirm)\n"
        "/status — current session info\n"
        "/cancel — abort pending wipe\n",
        buttons=[[
            Button.inline("Inventory", b"inv"),
            Button.inline("Wipe", b"wipe"),
        ]],
    )


@BOT.on(events.CallbackQuery)
async def cb(e):
    if not is_admin(e.sender_id):
        return await e.answer("not authorized", alert=True)

    if e.data == b"inv":
        await e.edit("running inventory…")
        c = await ensure_client()
        rows = await wiper.inventory(c)
        lines = [
            f"{r['kind']:10} | {r['id']:<14} | {r['name']}"
            for r in rows
        ]
        await e.edit(f"total: {len(rows)}\n\n" + "\n".join(lines[:60]))
    elif e.data == b"wipe":
        await e.edit("wipe requested — send `/confirm` in chat to proceed")


@BOT.on(events.NewMessage(pattern=r"^/inventory$"))
async def inv(e):
    if not is_admin(e.sender_id):
        return
    c = await ensure_client()
    rows = await wiper.inventory(c)
    lines = [
        f"{r['kind']:10} | {r['id']:<14} | {r['name']}"
        for r in rows
    ]
    await e.reply(f"total: {len(rows)}\n\n" + "\n".join(lines))


@BOT.on(events.NewMessage(pattern=r"^/confirm$"))
async def confirm(e):
    if not is_admin(e.sender_id):
        return

    c = await ensure_client()
    msg = await e.reply("starting wipe…")

    async def progress(done, total, name, stats):
        await msg.edit(
            f"{done}/{total} | ok={stats['ok']} fail={stats['fail']} "
            f"skip={stats['skip']} blocked={stats['blocked']}\n"
            f"{name[:30]}"
        )

    stats = await wiper.wipe(c, UC["me_id"], progress)
    await msg.edit(
        f"done — ok={stats['ok']} fail={stats['fail']} "
        f"skip={stats['skip']} blocked={stats['blocked']}"
    )


@BOT.on(events.NewMessage(pattern=r"^/status$"))
async def status(e):
    if not is_admin(e.sender_id):
        return

    c = UC["client"]
    if not c:
        return await e.reply("no user client connected")

    me = await c.get_me()
    await e.reply(f"user: {me.first_name} (@{me.username}) id={me.id}")


@BOT.on(events.NewMessage(pattern=r"^/cancel$"))
async def cancel(e):
    if not is_admin(e.sender_id):
        return
    await e.reply("nothing to cancel (wipe is not queueable)")


async def ensure_client():
    if UC["client"] is None or not UC["client"].is_connected():
        UC["client"] = await wiper.start_user_client(config)
        me = await UC["client"].get_me()
        UC["me_id"] = me.id
    return UC["client"]


async def main():
    await BOT.start(bot_token=config.BOT_TOKEN)
    print("[+] bot running")
    await BOT.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
