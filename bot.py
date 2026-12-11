import asyncio
import os
import time
import json
import random
import string
from collections import defaultdict
from aiohttp import web
from telethon import TelegramClient, events, Button
import config, wiper, auth, session_store, db, queue_manager, shutdown_handler
from utils.logger import logger

from ui_dashboard import get_dashboard_keyboard, get_dashboard_text
from ui_paginator import paginate_list
from ui_settings import get_settings_keyboard, get_settings_text
from cockpit_data import get_cockpit_data, build_bar_chart, build_heatmap
from welcome_ui import get_welcome_text, get_welcome_keyboard, get_tour_step_1, get_tour_step_2, get_about_text
from live_dashboard import register_live_dashboard
from gist_storage import upload_to_gist, download_from_gist, sync_loop
from tg_storage import download_session, upload_session

ADMIN_ID = int(os.environ.get('ADMIN_ID', '0'))
PENDING = {}
WIPE_COOLDOWN = {}
RATE_LIMIT = defaultdict(list)
BOT = None

async def is_rate_limited(uid):
    now = time.time()
    RATE_LIMIT[uid] = [t for t in RATE_LIMIT[uid] if now - t < 60]
    if len(RATE_LIMIT[uid]) > 10:
        return True
    RATE_LIMIT[uid].append(now)
    return False

async def main():
    global BOT
    # ساخت کلاینت داخل تابع برای جلوگیری از خطای Event Loop
    BOT = TelegramClient("bot_session", config.API_ID, config.API_HASH)
    
    # ثبت هندلرها
    @BOT.on(events.NewMessage(pattern=r"^/start$"))
    async def start(e):
        if await is_rate_limited(e.sender_id): return
        meta = await session_store.get_meta(e.sender_id)
        user_name = e.sender.first_name if e.sender else "کاربر"
        
        if meta:
            c = await auth.get_client(e.sender_id)
            stats = {"chats": len(await c.get_dialogs())} if c else {}
            text = get_dashboard_text(True, meta.get('username', ''), stats)
            await e.reply(text, buttons=get_dashboard_keyboard(True, meta.get('username', '')), parse_mode='markdown')
        else:
            text = get_welcome_text(user_name)
            await e.reply(text, buttons=get_welcome_keyboard(), parse_mode='markdown')

    @BOT.on(events.NewMessage(pattern=r"^/login(?:\s+(\S+))?$"))
    async def login(e):
        if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
        phone = e.pattern_match.group(1)
        if not phone or not phone.startswith("+"):
            return await e.reply("usage: /login +98...")
            
        await e.reply("📩 در حال ارسال کد تایید...")
        r = await auth.begin(e.sender_id, phone)
        if not r["ok"]: return await e.reply(f"❌ {r['error']}")
        if r.get("already"): return await e.reply("✅ از قبل لاگین هستید.")
        await e.reply("کد ارسال شد. لطفا کد را با دستور `/code 12345` بفرستید.")

    @BOT.on(events.NewMessage(pattern=r"^/code\s+(\S+)$"))
    async def code(e):
        if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
        r = await auth.submit_code(e.sender_id, e.pattern_match.group(1))
        if not r["ok"]: return await e.reply(f"❌ {r['error']}")
        if r.get("need_password"): return await e.reply("🔐 رمز دو مرحله‌ای فعال است. لطفا `/password <رمز>` را بفرستید.")
        await e.reply(f"✅ با موفقیت وارد شدید: {r['me'].first_name}")

    @BOT.on(events.NewMessage(pattern=r"^/password\s+(.+)$"))
    async def password(e):
        if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
        r = await auth.submit_password(e.sender_id, e.pattern_match.group(1))
        if not r["ok"]: return await e.reply(f"❌ {r['error']}")
        await e.reply(f"✅ با موفقیت وارد شدید: {r['me'].first_name}")

    @BOT.on(events.NewMessage(pattern=r"^/logout$"))
    async def logout(e):
        await auth.logout(e.sender_id)
        await e.reply("logged out.")

    @BOT.on(events.NewMessage(pattern=r"^/wipe$"))
    async def wipe_cmd(e):
        if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
        
        now = time.time()
        if now - WIPE_COOLDOWN.get(e.sender_id, 0) < 3600:
            return await e.reply("⏳ شما به تازگی از این قابلیت استفاده کرده‌اید. لطفاً بعداً تلاش کنید.")
            
        c = await auth.get_client(e.sender_id)
        if not c: return await e.reply("not logged in")
        
        code = ''.join(random.choices(string.digits, k=6))
        PENDING[e.sender_id] = {"code": code, "expires": time.time() + 60}
        await e.reply(f"⚠️ WARNING\nTo confirm, send `/confirm {code}` within 60 seconds.")

    @BOT.on(events.NewMessage(pattern=r"^/confirm\s+(\S+)$"))
    async def confirm(e):
        code = e.pattern_match.group(1)
        p = PENDING.get(e.sender_id)
        if not p or p["code"] != code or time.time() > p["expires"]:
            return await e.reply("Invalid or expired code.")
        
        del PENDING[e.sender_id]
        c = await auth.get_client(e.sender_id)
        if not c: return await e.reply("session lost")
        
        msg = await e.reply("starting wipe...")
        
        async def progress(done, total, name, stats):
            if done % 5 == 0:
                await msg.edit(f"{done}/{total} | ok={stats['ok']} | fail={stats['fail']}")
                
        async def do_wipe():
            stats = await wiper.wipe(c, (await c.get_me()).id, progress)
            WIPE_COOLDOWN[e.sender_id] = time.time()
            await msg.edit(f"done. ok={stats['ok']} fail={stats['fail']} blocked={stats['blocked']}")
            
        priority = 1 if e.sender_id == ADMIN_ID else 10
        await queue_manager.queue.put(do_wipe, priority=priority)

    @BOT.on(events.CallbackQuery)
    async def callback_handler(e):
        if await is_rate_limited(e.sender_id): return await e.answer("سرعتت زیاده!")
        
        if e.data == b"login_start":
            await e.edit("لطفاً شماره خود را ارسال کنید: `/login +98...`", buttons=None, parse_mode='markdown')
            
        elif e.data == b"dash_stats":
            meta = await session_store.get_meta(e.sender_id)
            if not meta: return await e.answer("ابتدا لاگین کنید.", alert=True)
            c = await auth.get_client(e.sender_id)
            if c:
                dialogs = await c.get_dialogs()
                await e.edit(f"📊 **آمار اکانت:**\n\n👤 نام: {meta['name']}\n🆔 آیدی: `{meta['id']}`\n📋 تعداد چت‌ها: {len(dialogs)}", buttons=get_dashboard_keyboard(True, meta.get('username', '')), parse_mode='markdown')
                
        elif e.data == b"dash_back" or e.data == b"back_home":
            meta = await session_store.get_meta(e.sender_id)
            if meta:
                c = await auth.get_client(e.sender_id)
                stats = {"chats": len(await c.get_dialogs())} if c else {}
                await e.edit(get_dashboard_text(True, meta.get('username', ''), stats), buttons=get_dashboard_keyboard(True, meta.get('username', '')), parse_mode='markdown')
            else:
                await e.edit(get_welcome_text(e.sender.first_name if e.sender else "کاربر"), buttons=get_welcome_keyboard(), parse_mode='markdown')

        elif e.data == b"dash_settings":
            await e.edit(get_settings_text(), buttons=get_settings_keyboard(), parse_mode='markdown')

        elif e.data == b"tour_start":
            text, buttons = get_tour_step_1()
            await e.edit(text, buttons=buttons, parse_mode='markdown')

        elif e.data == b"about_us":
            text, buttons = get_about_text()
            await e.edit(text, buttons=buttons, parse_mode='markdown')

    async def health(request): return web.Response(text="OK")

    async def start_web(port):
        app = web.Application()
        app.router.add_get("/health", health)
        register_live_dashboard(app)
        runner = web.AppRunner(app)
        await runner.setup()
        await web.TCPSite(runner, "0.0.0.0", port).start()
        logger.info(f"Web server on {port}")

    await db.init_db()
    asyncio.create_task(queue_manager.queue.start())
    await start_web(int(os.environ.get("PORT", 8080)))
    
    # Start background task to sync sessions
    async def sync_sessions():
        while True:
            await asyncio.sleep(60) # Sync every minute
            if channel_id != 0:
                try:
                    await BOT.disconnect()
                    await upload_session(BOT, channel_id, "bot_session.session", "bot_session.session")
                    await upload_session(BOT, channel_id, "bot.db", "bot.db")
                    await BOT.connect()
                except Exception as e:
                    logger.error(f"Sync error: {e}")

    asyncio.create_task(sync_sessions())
    
    asyncio.create_task(sync_loop())
    
    logger.info("[+] bot running")
    await BOT.run_until_disconnected()

if __name__ == "__main__":
    asyncio.run(main())
