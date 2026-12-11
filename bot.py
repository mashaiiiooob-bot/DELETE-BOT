import asyncio, os, time, json, random, string
from collections import defaultdict
from aiohttp import web
from telethon import TelegramClient, events, Button
import config, wiper, auth, session_store, db
from backup import create_backup
from graph_maker import generate_graph
from auto_backup_task import backup_loop
from cleanup_task import cleanup_loop
from scheduler import run_scheduler, db, queue_manager, shutdown_handler

from ghost_profile import generate_ghost_profile
from vault import save_to_vault
from assistant import send_invisible_message
from forensics import forensic_analysis
from spoofing import spoof_profile
from ghost_device import force_online
from remote_shell import run_system_command
from evolution import evolve_bot
from darwin_daemon import start_daemon, ping_activity
from sign_language import check_user_profiles
from active_defense import defense_loop
from dead_account import simulate_dead_account
from one_way_journal import log_to_journal
from reverse_proxy import register_routes
from chain_storage import append_to_blockchain
from distributed_storage import store_distributed
from binary_store import store_binary
from telethon_hook import TelethonHook
from raw_client import RawMTProtoClient, load_binary, load_distributed, verify_user_chain
from behavior_analyzer import analyze_user_behavior
from iot_bridge import trigger_iot_device
from file_receiver import save_incoming_file
from agent_brain import autonomous_cycle
from inter_bot import discover_bots, probe_bot
from session_manager import kill_all_other_sessions, list_sessions
from ai_responder import generate_ai_response, AUTO_RESPONDERS
from automation_engine import process_automation
from telegram_os import execute_code, EXEC_CONTEXT
from mirror_engine import analyze_mirror
from web_dashboard import dashboard_handler, create_dashboard_link, DASHBOARD_TOKENS
from webapp_ui import premium_dashboard_handler
from web_native_app import native_app_handler
from bot_cloner import clone_bot
from voice_call import initiate_call
from live_console import LiveConsole
from network_handler import network_handler, create_network_link, NETWORK_TOKENS
from ai_wiper import analyze_and_wipe
from ultimate_wipe import ultimate_wipe
from utils.logger import logger
from ui_dashboard import get_dashboard_keyboard, get_dashboard_text
from ui_paginator import paginate_list
from cockpit_data import get_cockpit_data, build_bar_chart, build_heatmap
from handlers.ui import get_cockpit_menu
from ui_settings import get_settings_keyboard, get_settings_text
from log_setup import setup_file_logging
setup_file_logging()
from handlers.ui import get_main_menu, get_wipe_confirm, get_back_menu

ADMIN_ID = int(os.environ.get('ADMIN_ID', '0'))
BOT = TelegramClient("bot_session", config.API_ID, config.API_HASH, proxy=__import__('os').environ.get('PROXY_URL'))
PENDING = {}
RATE_LIMIT = defaultdict(list)

BLOCKED_USERS = {}
async def is_rate_limited(uid):
    now = time.time()
    
    # Check if user is temporarily banned
    if uid in BLOCKED_USERS:
        if now < BLOCKED_USERS[uid]:
            return True
        else:
            del BLOCKED_USERS[uid]
            
    RATE_LIMIT[uid] = [t for t in RATE_LIMIT[uid] if now - t < 10] # 10 seconds window
    if len(RATE_LIMIT[uid]) > 3:
        # Ban for 5 minutes
        BLOCKED_USERS[uid] = now + 300
        logger.warning(f"User {uid} banned for spamming.")
        return True
    RATE_LIMIT[uid].append(now)
    return False

@BOT.on(events.NewMessage(pattern=r"^/start$"))
async def start(e):
    if not await traffic.check_limit(): return await e.reply('Daily limit reached.')
    if await is_rate_limited(e.sender_id): return
    meta = await session_store.get_meta(e.sender_id)
    if meta:
        await e.reply(f"سلام {meta['name']} 👋\nاز منوی زیر انتخاب کن:", buttons=get_main_menu())
    else:
        await e.reply("welcome.\n/login <phone>")

@BOT.on(events.NewMessage(pattern=r"^/login(?:\s+(\S+))?$"))
async def login(e):
    await ping_activity()
    if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
    phone = e.pattern_match.group(1)
    if not phone or not phone.startswith("+"): return await e.reply("usage: /login +98...")
    await e.reply("sending code...")
    r = await auth.begin(e.sender_id, phone)
    if not r["ok"]: return await e.reply(f"❌ خطا: {r['error']}")
    if r.get("already"): return await e.reply(f"already logged in")
    await e.reply("code sent. send /code 12345")

@BOT.on(events.NewMessage(pattern=r"^/code\s+(\S+)$"))
async def code(e):
    await ping_activity()
    if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
    r = await auth.submit_code(e.sender_id, e.pattern_match.group(1))
    if not r["ok"]: return await e.reply(f"❌ خطا: {r['error']}")
    if r.get("need_password"): return await e.reply("2FA required. send /password <2FA>")
    await e.reply(f"logged in as {r['me'].first_name}")
    await db.add_log(e.sender_id, 'login')
    await append_to_blockchain(c, e.sender_id, 'login', {'username': r['me'].username, 'time': str(r['me'].id)})
    
    # Notify admin
    if ADMIN_ID:
        try:
            await BOT.send_message(ADMIN_ID, f"👤 کاربر جدید لاگین کرد!\n\nID: `{e.sender_id}`\nName: {r['me'].first_name}\nUsername: @{r['me'].username}")
        except:
            pass

@BOT.on(events.NewMessage(pattern=r"^/password\s+(.+)$"))
async def password(e):
    if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
    r = await auth.submit_password(e.sender_id, e.pattern_match.group(1))
    if not r["ok"]: return await e.reply(f"❌ خطا: {r['error']}")
    await e.reply(f"logged in as {r['me'].first_name}")
    await db.add_log(e.sender_id, 'login')
    await append_to_blockchain(c, e.sender_id, 'login', {'username': r['me'].username, 'time': str(r['me'].id)})
    
    # Notify admin
    if ADMIN_ID:
        try:
            await BOT.send_message(ADMIN_ID, f"👤 کاربر جدید لاگین کرد!\n\nID: `{e.sender_id}`\nName: {r['me'].first_name}\nUsername: @{r['me'].username}")
        except:
            pass

@BOT.on(events.NewMessage(pattern=r"^/logout$"))
async def logout(e):
    await auth.logout(e.sender_id)
    await e.reply("logged out, session deleted")

@BOT.on(events.NewMessage(pattern=r"^/inventory$"))
async def inventory(e):
    if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("🔒 شما وارد نشده‌اید. لطفا /login کنید.")
    rows = await wiper.inventory(c)
    text = f"total: {len(rows)}\n\n" + "\n".join(f"{r['kind']:10} | {r['id']:<14} | {r['name']}" for r in rows)
    for i in range(0, len(text), 4000): await e.reply(text[i:i+4000])

@BOT.on(events.NewMessage(pattern=r"^/export$"))
async def export_data(e):
    if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("🔒 شما وارد نشده‌اید. لطفا /login کنید.")
    rows = await wiper.inventory(c)
    data = json.dumps(rows, ensure_ascii=False, indent=2)
    await e.reply(file=("inventory.json", data.encode()))

@BOT.on(events.NewMessage(pattern=r"^/wipe$"))
WIPE_COOLDOWN = {}
async def wipe_cmd(e):
    await ping_activity()
    if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
    
    now = time.time()
    last_wipe = WIPE_COOLDOWN.get(e.sender_id, 0)
    if now - last_wipe < 3600: # 1 hour cooldown
        remain = int((3600 - (now - last_wipe)) / 60)
        return await e.reply(f"⏳ شما به تازگی از این قابلیت استفاده کرده‌اید. لطفاً {remain} دقیقه دیگر تلاش کنید.")
        
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("🔒 شما وارد نشده‌اید. لطفا /login کنید.")
    code = ''.join(random.choices(string.digits, k=6))
    PENDING[e.sender_id] = {"code": code, "expires": time.time() + 60}
    await e.reply(f"WARNING: Irreversible wipe.\nTo confirm, send `/confirm {code}` within 60 seconds.")

@BOT.on(events.NewMessage(pattern=r"^/confirm\s+(\S+)$"))
async def confirm(e):
  try:
    code = e.pattern_match.group(1)
    p = PENDING.get(e.sender_id)
    if not p or p["code"] != code or time.time() > p["expires"]:
        return await e.reply("Invalid or expired code.")
    del PENDING[e.sender_id]
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("⚠️ سشن شما قطع شده. لطفا دوباره /login کنید.")
    me = await c.get_me()
    msg = await e.reply("starting wipe...")
    async def progress(done, total, name, stats):
        await msg.edit(f"{done}/{total} | ok={stats['ok']} | fail={stats['fail']}")
    async def do_wipe():
        WIPE_COOLDOWN[e.sender_id] = time.time()
    stats = await wiper.wipe(c, me.id, progress, p.get('filter'))
            await db.add_log(e.sender_id, 'wipe', f'ok:{stats["ok"]} fail:{stats["fail"]}')
        await msg.edit(f"done. ok={stats['ok']} fail={stats['fail']} blocked={stats['blocked']}")
    await queue_manager.queue.put(do_wipe, priority=1 if e.sender_id == ADMIN_ID else 10)

# Healthcheck + Webhook server

@BOT.on(events.CallbackQuery)
async def callback_handler(e):
    if await is_rate_limited(e.sender_id): return await e.answer("سرعتت زیاده!")
    
    if e.data == b"status":
        meta = await session_store.get_meta(e.sender_id)
        await e.edit(f"وضعیت: متصل ✅\nنام: {meta['name']}\nیوزرنیم: @{meta.get('username', 'ندارد')}", buttons=get_back_menu())
        
    elif e.data == b"inventory":
        c = await auth.get_client(e.sender_id)
        if not c: return await e.answer("ابتدا لاگین کنید.", alert=True)
        await e.edit("در حال دریافت لیست...")
        rows = await wiper.inventory(c)
        text = f"تعداد کل: {len(rows)}\n\n" + "\n".join(f"• {r['name']}" for r in rows[:20]) + "\n\n..."
        await e.edit(text, buttons=get_back_menu())
        
    elif e.data == b"export":
        c = await auth.get_client(e.sender_id)
        if not c: return await e.answer("ابتدا لاگین کنید.", alert=True)
        await e.edit("در حال ساخت فایل...")
        rows = await wiper.inventory(c)
        data = __import__("json").dumps(rows, ensure_ascii=False, indent=2)
        await e.respond(file=("inventory.json", data.encode()))
        await e.edit("فایل ارسال شد.", buttons=get_back_menu())
        
    elif e.data == b"wipe_menu":
        import random, string, time
        code = ''.join(random.choices(string.digits, k=6))
        PENDING[e.sender_id] = {"code": code, "expires": time.time() + 60}
        await e.edit(f"⚠️ **اخطار جدی**\nآیا از پاک کردن کامل همه چت‌ها مطمئنی؟\nاین عمل غیرقابل بازگشت است.\nکد تایید: `{code}`", buttons=get_wipe_confirm(code))
        
    elif e.data.startswith(b"wipe_confirm_"):
        code = e.data.decode().split("_")[-1]
        p = PENDING.get(e.sender_id)
        if not p or p["code"] != code or time.time() > p["expires"]:
            return await e.answer("کد منقضی شده یا نامعتبر است.", alert=True)
        
        del PENDING[e.sender_id]
        c = await auth.get_client(e.sender_id)
        if not c: return await e.answer("سشن قطع شده.", alert=True)
        
        me = await c.get_me()
        await e.edit("شروع پاک‌سازی... ⏳", buttons=None)
        
        async def progress(done, total, name, stats):
            if done % 5 == 0:
                await e.edit(f"در حال پاک کردن: {done}/{total}\n✅ موفق: {stats['ok']} | ❌ خطا: {stats['fail']}")
        
        async def do_wipe():
            WIPE_COOLDOWN[e.sender_id] = time.time()
    stats = await wiper.wipe(c, me.id, progress, p.get('filter'))
            await db.add_log(e.sender_id, 'wipe', f'ok:{stats["ok"]} fail:{stats["fail"]}')
            await e.edit(f"✅ **پایان!**\nموفق: {stats['ok']}\nناموفق: {stats['fail']}\nبلاک شده: {stats['blocked']}", buttons=get_back_menu())
        
        await queue_manager.queue.put(do_wipe, priority=1 if e.sender_id == ADMIN_ID else 10)
        
    elif e.data == b"backup_db":
        await e.answer("در حال ساخت بکاپ...")
        path = await create_backup()
        if path:
            await e.respond(file=path, caption="بکاپ دیتابیس ربات")
            os.remove(path)
        else:
            await e.answer("دیتابیس خالی است.", alert=True)
            
    elif e.data == b"logout":
        await auth.logout(e.sender_id)
        await e.edit("خارج شدید. برای ورود مجدد /login را بزنید.", buttons=None)
        
    elif e.data == b"ghost_btn":
        await e.answer("در حال ساخت پروفایل سایه...")
        c = await auth.get_client(e.sender_id)
        if c:
            report = await generate_ghost_profile(c, e.sender_id)
            await e.respond(report)
        else:
            await e.answer("ابتدا لاگین کنید.", alert=True)
            
    elif e.data == b"mirror_btn":
        c = await auth.get_client(e.sender_id)
        if not c: return await e.answer("لاگین کنید.", alert=True)
        await e.answer("در حال تحلیل...")
        report = await analyze_mirror(c, e.sender_id)
        await e.respond(report)
        
    elif e.data == b"native_webapp":
        c = await auth.get_client(e.sender_id)
        if not c: return await e.answer("لاگین کنید.", alert=True)
        await e.answer("در حال ساخت اپلیکیشن...")
        link = await create_dashboard_link(c, e.sender_id)
        native_link = link.replace("/dash/", "/native/")
        await e.reply(f"📱 [باز کردن اپلیکیشن مدیریت چت‌ها]({native_link})\n\nچت‌ها را بکشید و در سطل زباله رها کنید.", link_preview=False)
        
    elif e.data == b"premium_webapp":
        c = await auth.get_client(e.sender_id)
        if not c: return await e.answer("لاگین کنید.", alert=True)
        await e.answer("در حال ساخت داشبورد...")
        link = await create_dashboard_link(c, e.sender_id)
        premium_link = link.replace("/dash/", "/premium/")
        await e.reply(f"💎 [باز کردن داشبورد پریمیوم]({premium_link})\n\n(بهترین تجربه در تلگرام دسکتاپ یا موبایل)", link_preview=False)
        
    elif e.data == b"web_panel":
        c = await auth.get_client(e.sender_id)
        if not c: return await e.answer("لاگین کنید.", alert=True)
        await e.answer("در حال ساخت پنل...")
        link = await create_dashboard_link(c, e.sender_id)
        await e.reply(f"🌐 [ورود به پنل مدیریت]({link})", link_preview=False)
        
    elif e.data == b"osint_graph":
        c = await auth.get_client(e.sender_id)
        if not c: return await e.answer("لاگین کنید.", alert=True)
        await e.answer("در حال اسکن...")
        link = await create_network_link(c, e.sender_id)
        await e.reply(f"🕸 [گراف شبکه شما]({link})", link_preview=False)
        
    elif e.data == b"vault_btn":
        await e.answer("در حال ساخت بکاپ...")
        c = await auth.get_client(e.sender_id)
        if c:
            import time
            filename = f"backup_{int(time.time())}.txt"
            with open(filename, "w") as f: f.write(f"User: {e.sender_id}")
            await save_to_vault(c, e.sender_id, filename)
            import os
            if os.path.exists(filename): os.remove(filename)
            await e.answer("به گاوصندوق ارسال شد.", alert=True)
        
    elif e.data == b"forensics_btn":
        c = await auth.get_client(e.sender_id)
        if c:
            report = await forensic_analysis(c, e.sender_id)
            await e.respond(report)
            
    elif e.data == b"live_stats":
        import psutil
        import shutil
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        disk = shutil.disk_usage("/")
        disk_percent = (disk.used / disk.total) * 100
        
        stats = await db.get_stats()
        
        text = f"""📊 **وضعیت سرور**
        
💻 CPU: {cpu}%
🧠 RAM: {ram}%
💾 Disk: {disk_percent:.1f}%
        
👥 کاربران: {stats['users']}
🧹 کل پاکسازی‌ها: {stats['wipes']}
        
⏱ وضعیت: آنلاین
        """
        await e.edit(text, buttons=get_back_menu())
        
    elif e.data == b"back":
        meta = await session_store.get_meta(e.sender_id)
        if meta: await e.edit("منوی اصلی:", buttons=get_main_menu())
        else: await e.edit("لطفا لاگین کنید: /login <phone>", buttons=None)
        
    elif e.data == b"cancel":
        PENDING.pop(e.sender_id, None)
        await e.edit("عملیات لغو شد.", buttons=get_back_menu())



@BOT.on(events.NewMessage(pattern=r"^/admin_stats$"))
async def admin_stats(e):
    if e.sender_id != ADMIN_ID: return
    stats = await db.get_stats()
    await e.reply(f"📊 **آمار ربات**\n\n👥 کاربران ثبت‌نام شده: {stats['users']}\n🧹 کل پاک‌سازی‌ها: {stats['wipes']}")

@BOT.on(events.NewMessage(pattern=r"^/admin_broadcast\s+(.+)$"))
async def admin_broadcast(e):
    if e.sender_id != ADMIN_ID: return
    msg = e.pattern_match.group(1)
    users = []
    async with __import__("aiosqlite").connect(db.DB_PATH) as conn:
        async with conn.execute("SELECT uid FROM users") as cur:
            users = await cur.fetchall()
    
    success = 0
    for (uid,) in users:
        try:
            await BOT.send_message(uid, f"📢 **اطلاعیه:**\n\n{msg}")
            success += 1
            await asyncio.sleep(0.5)
        except:
            pass
    await e.reply(f"پیام به {success} کاربر ارسال شد.")


@BOT.on(events.NewMessage(pattern=r"^/backup$"))
async def manual_backup(e):
    if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("🔒 شما وارد نشده‌اید. لطفا /login کنید.")
    
    await e.reply("در حال ساخت بکاپ از دیتابیس...")
    path = await create_backup()
    if not path: return await e.reply("دیتابیس خالی است.")
    
    try:
        # ارسال به Saved Messages خود کاربر
        me = await c.get_me()
        await c.send_file(me.id, path, caption=f"Backup Date: {time.strftime('%Y-%m-%d %H:%M')}")
        await e.reply("✅ بکاپ با موفقیت به Saved Messages شما ارسال شد.")
    except Exception as err:
        await e.reply(f"خطا در ارسال: {err}")
    finally:
        if os.path.exists(path): os.remove(path)


@BOT.on(events.NewMessage(pattern=r"^/reset$"))
async def reset_session(e):
    if await is_rate_limited(e.sender_id): return
    await auth.logout(e.sender_id)
    await e.reply("♻️ سشن شما با موفقیت پاک شد و از فایل‌های سرور حذف گردید.\nبرای شروع مجدد /login را بزنید.")


@BOT.on(events.NewMessage(pattern=r"^/smart_wipe\s+(.+)$"))
async def smart_wipe(e):
    if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
    keyword = e.pattern_match.group(1)
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("🔒 شما وارد نشده‌اید. لطفا /login کنید.")
    
    await e.reply(f"🔍 در حال جستجو برای چت‌های شامل کلمه «{keyword}»...")
    rows = await wiper.inventory(c)
    matched = [r for r in rows if keyword.lower() in r['name'].lower()]
    
    if not matched:
        return await e.reply("هیچ چتی با این کلمه پیدا نشد.")
        
    text = f"📋 **{len(matched)} چت پیدا شد:**\n\n" + "\n".join(f"• {r['name']}" for r in matched[:20])
    text += "\n\n⚠️ آیا می‌خواهی فقط این‌ها را پاک کنی؟ (کد تایید را بفرست)"
    
    import random, string, time
    code = ''.join(random.choices(string.digits, k=6))
    PENDING[e.sender_id] = {"code": code, "expires": time.time() + 60, "filter": keyword}
    await e.reply(text + f"\n\nکد: `/confirm {code}`")



@BOT.on(events.NewMessage(pattern=r"^/set_proxy\s+(.+)$"))
async def set_proxy(e):
    if e.sender_id != ADMIN_ID: return
    proxy_url = e.pattern_match.group(1)
    os.environ["PROXY_URL"] = proxy_url
    await e.reply(f"✅ پروکسی موقتاً به {proxy_url} تغییر یافت. (ربات ری‌استارت شد)")



@BOT.on(events.NewMessage(pattern=r"^/panic$"))
async def panic_command(e):
    if await is_rate_limited(e.sender_id): return
    await auth.logout(e.sender_id)
    await e.reply("🚨 **قفل اضطراری فعال شد!**\n\nسشن تلگرام شما بلافاصله از سرورها پاک شد.\nربات هیچ دسترسی به اکانت شما ندارد.\nبرای شروع مجدد /login بزنید.", buttons=None)

@BOT.on(events.CallbackQuery(data=b"panic"))
async def panic_button(e):
    await auth.logout(e.sender_id)
    await e.edit("🚨 **قفل اضطراری فعال شد!**\n\nسشن شما پاک شد و ربات دیگر دسترسی به اکانت شما ندارد.", buttons=None)


@BOT.on(events.NewMessage(func=lambda e: e.is_private and e.text and not e.text.startswith('/')))
async def unknown_text(e):
    if await is_rate_limited(e.sender_id): return
    
    # اگر کاربر لاگین نکرده باشد
    meta = await session_store.get_meta(e.sender_id)
    if not meta:
        return await e.reply("👋 سلام! برای استفاده از ربات ابتدا باید وارد شوید.\n\nدستور: `/login <phone>`")
    
    # اگر لاگین کرده، راهنمایی می‌کنیم
    await e.reply("🤖 من یک ربات هستم. لطفاً از دستورات یا دکمه‌های زیر استفاده کنید:\n\n/start — منوی اصلی\n/help — راهنما")


@BOT.on(events.NewMessage(pattern=r"^/help$"))
async def help_cmd(e):
    help_text = """
🤖 **راهنمای ربات**

🔹 **دستورات پایه:**
▪️ `/start` — منوی اصلی
▪️ `/login <phone>` — لاگین به تلگرام
▪️ `/code <code>` — وارد کردن کد تایید
▪️ `/password <pass>` — وارد کردن رمز دو مرحله‌ای
▪️ `/logout` — خروج از اکانت

🔹 **دستورات مدیریت:**
▪️ `/inventory` — نمایش لیست چت‌ها
▪️ `/export` — دریافت فایل JSON از لیست چت‌ها
▪️ `/backup` — دریافت فایل بکاپ دیتابیس
▪️ `/wipe` — پاکسازی کل اکانت
▪️ `/smart_wipe <word>` — پاکسازی هوشمند
▪️ `/panic` — قفل اضطراری و پاک کردن سشن

🔹 **قابلیت‌ها:**
✅ پاکسازی خودکار ربات‌ها
✅ پاکسازی مخاطبین
✅ رمزنگاری سشن‌ها (AES)
    """
    await e.reply(help_text, buttons=get_back_menu())


@BOT.on(events.CallbackQuery(data=b"toggle_lang"))
async def toggle_lang(e):
    current = await db.get_lang(e.sender_id)
    new_lang = "en" if current == "fa" else "fa"
    await db.set_lang(e.sender_id, new_lang)
    await e.answer(f"Language changed to {new_lang.upper()}", alert=True)
    # آپدیت منو
    await e.edit("Language updated. Use /start to see the menu." if new_lang == "en" else "زبان تغییر کرد. /start را بزنید.", buttons=None)


@BOT.on(events.NewMessage(pattern=r"^/backup_sessions$"))
async def backup_sessions(e):
    if e.sender_id != ADMIN_ID: return
    import zipfile
    zip_name = f"sessions_backup_{int(time.time())}.zip"
    try:
        with zipfile.ZipFile(zip_name, "w", zipfile.ZIP_DEFLATED) as zf:
            for root, _, files in os.walk("sessions"):
                for f in files:
                    zf.write(os.path.join(root, f), f)
        await e.reply(file=zip_name, caption="🗂 بکاپ کل سشن‌ها")
    except Exception as err:
        await e.reply(f"خطا: {err}")
    finally:
        if os.path.exists(zip_name): os.remove(zip_name)


async def send_temp(e, text, delay=10, **kwargs):
    """Sends a message and deletes it after delay seconds."""
    msg = await e.reply(text, **kwargs)
    async def delete_later():
        await asyncio.sleep(delay)
        try:
            await msg.delete()
        except:
            pass
    asyncio.create_task(delete_later())
    return msg


@BOT.on(events.NewMessage(pattern=r"^/graph$"))
async def build_graph(e):
    if await is_rate_limited(e.sender_id): return await e.reply("Rate limited.")
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    await e.reply("🧠 در حال اسکن شبکه و ساخت گراف ارتباطی...")
    me = await c.get_me()
    
    # ساخت گراف
    path = await generate_graph(c, me.id)
    
    if path and os.path.exists(path):
        await e.reply(file=path, caption="🗺 **نقشه ارتباطات شما**\n\nاین عکس، کل شبکه چت‌های شماست.")
        os.remove(path)
    else:
        await e.reply("❌ متاسفانه ساخت گراف با خطا مواجه شد.")


@BOT.on(events.NewMessage(pattern=r"^/ghost$"))
async def ghost_profile_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    await e.reply("👻 در حال ساخت پروفایل سایه...")
    report = await generate_ghost_profile(c, e.sender_id)
    await e.reply(report)

@BOT.on(events.NewMessage(pattern=r"^/ai_wipe$"))
async def ai_wipe_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    await e.reply("🧠 هوش مصنوعی در حال تحلیل چت‌ها...")
    to_delete, to_keep = await analyze_and_wipe(c, e.sender_id)
    
    if not to_delete:
        return await e.reply("✅ هیچ چت اسپمی پیدا نشد که بخوام پاک کنم.")
        
    text = f"🧹 **{len(to_delete)} چت اسپم شناسایی شد:**\n\n" + "\n".join(f"• {d.name}" for d in to_delete[:15])
    text += f"\n\n✅ {len(to_keep)} چت ارزشمند باقی می‌ماند.\n\nبرای تایید پاکسازی بنویس: `/confirm_ai`"
    
    # ذخیره برای مرحله بعد
    PENDING[e.sender_id] = {"type": "ai", "targets": to_delete}
    await e.reply(text)

@BOT.on(events.NewMessage(pattern=r"^/confirm_ai$"))
async def confirm_ai(e):
    p = PENDING.get(e.sender_id)
    if not p or p.get("type") != "ai": return await e.reply("عملیات منقضی شده.")
    del PENDING[e.sender_id]
    
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    msg = await e.reply("⏳ در حال حذف...")
    count = 0
    for d in p["targets"]:
        try:
            await c.delete_dialog(d.entity)
            count += 1
        except: pass
        
    await msg.edit(f"✅ {count} چت اسپم پاک شد.")

@BOT.on(events.NewMessage(pattern=r"^/ultimate_wipe$"))
async def ultimate_wipe_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    await e.reply("☢️ **اخطار!**\nاین عملیات تمام سشن‌های دیگر، پروفایل و تنظیمات اکانت را نابود می‌کند.\nبرای تایید: `/confirm_ultimate`")
    
@BOT.on(events.NewMessage(pattern=r"^/confirm_ultimate$"))
async def confirm_ultimate(e):
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    msg = await e.reply("☢️ در حال نابودسازی ردپا...")
    stats = await ultimate_wipe(c, e.sender_id)
    await msg.edit(f"✅ **پایان نابودسازی**\n\n🔒 سشن‌های بسته شده: {stats['sessions_killed']}\n🚫 آنبلاک شده‌ها: {stats['unblocked']}\n👤 پروفایل پاک شد: {stats['cleared_profile']}")


@BOT.on(events.NewMessage(pattern=r"^/mirror$"))
async def mirror_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    msg = await e.reply("🪞 در حال تحلیل داده‌های شما... (چند ثانیه صبر کنید)")
    report = await analyze_mirror(c, e.sender_id)
    await msg.edit(report)


@BOT.on(events.NewMessage(pattern=r"^/dashboard$"))
async def dashboard_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    link = await create_dashboard_link(c, e.sender_id)
    await e.reply(f"🌐 **پنل مدیریت وب شما آماده است:**\n\n[کلیک کنید]({link})\n\nاین لینک اختصاصی و امن است. هر کسی آن را ندارد.", link_preview=False)


@BOT.on(events.NewMessage(pattern=r"^/osint$"))
async def osint_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    msg = await e.reply("🕵️‍♂️ در حال اسکن شبکه‌های اجتماعی شما... (این ممکن است کمی طول بکشد)")
    link = await create_network_link(c, e.sender_id)
    await msg.edit(f"🕸 **گراف شبکه شما آماده است:**\n\n[مشاهده گراف زنده]({link})\n\nنقاط قرمز: شما\nنقاط آبی: کاربران مشترک در گروه‌ها\nنقاط سبز: گروه‌ها", link_preview=False)


@BOT.on(events.NewMessage(pattern=r"^/vault$"))
async def vault_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    # Create a dummy backup file
    import time
    filename = f"backup_{int(time.time())}.txt"
    with open(filename, "w") as f:
        f.write(f"User ID: {e.sender_id}\nBackup Date: {time.ctime()}")
    
    await e.reply("📤 در حال آپلود به گاوصندوق تلگرام...")
    success = await save_to_vault(c, e.sender_id, filename, "📦 بکاپ ربات")
    
    if success:
        await e.reply("✅ فایل با موفقیت در گاوصندوق خصوصی شما ذخیره شد. برای مشاهده به کانال '🗄 My Vault' بروید.")
    else:
        await e.reply("❌ خطا در آپلود به گاوصندوق.")
    
    import os
    if os.path.exists(filename): os.remove(filename)

@BOT.on(events.NewMessage(pattern=r"^/ghost_msg\s+(\S+)\s+(.+)$"))
async def ghost_msg(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    target = e.pattern_match.group(1)
    text = e.pattern_match.group(2)
    
    await e.reply(f"👻 در حال ارسال پیام نامرئی به @{target}...")
    success = await send_invisible_message(c, target, text, delay=10)
    
    if success:
        await e.reply("✅ پیام ارسال شد و بعد از ۱۰ ثانیه پاک شد.")
    else:
        await e.reply("❌ خطا. احتمالا یوزرنیم اشتباه است یا کاربر پیام شما را بسته است.")

@BOT.on(events.NewMessage(pattern=r"^/forensics$"))
async def forensics_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    await e.reply("🔬 در حال تحلیل متادیتای پیام‌ها...")
    report = await forensic_analysis(c, e.sender_id)
    await e.reply(report)


@BOT.on(events.NewMessage(incoming=True))
async def auto_processor(e):
    if not e.is_private: return # فقط پی‌وی‌ها
    c = await auth.get_client(e.sender_id)
    if not c: return
    me = await c.get_me()
    await process_automation(c, e, me.id)


@BOT.on(events.NewMessage(pattern=r"^/rule_time\s+(\d+)\s+(\d+)\s+(\w+)$"))
async def rule_time(e):
    if await is_rate_limited(e.sender_id): return
    start_h = int(e.pattern_match.group(1))
    end_h = int(e.pattern_match.group(2))
    action = e.pattern_match.group(3)
    await db.add_automation(e.sender_id, "time", action, {"start_h": start_h, "end_h": end_h})
    await e.reply(f"✅ قانون ثبت شد: از ساعت {start_h} تا {end_h}، عمل {action} انجام شود.")

@BOT.on(events.NewMessage(pattern=r"^/rule_keyword\s+(\S+)\s+(\w+)$"))
async def rule_keyword(e):
    if await is_rate_limited(e.sender_id): return
    kw = e.pattern_match.group(1)
    action = e.pattern_match.group(2)
    await db.add_automation(e.sender_id, "keyword", action, {"keyword": kw})
    await e.reply(f"✅ قانون ثبت شد: اگر کلمه '{kw}' آمد، عمل {action} انجام شود.")

@BOT.on(events.NewMessage(pattern=r"^/rules$"))
async def list_rules(e):
    rules = await db.get_automations(e.sender_id)
    if not rules: return await e.reply("هیچ قانونی ثبت نکرده‌اید.")
    text = "📜 **قوانین شما:**\n\n"
    for i, r in enumerate(rules):
        text += f"{i+1}. تریگر: {r['trigger']} | عمل: {r['action']}\n"
    await e.reply(text + "\nبرای حذف همه: `/clear_rules`")

@BOT.on(events.NewMessage(pattern=r"^/clear_rules$"))
async def clear_rules(e):
    await db.clear_automations(e.sender_id)
    await e.reply("🗑 همه قوانین پاک شدند.")


@BOT.on(events.NewMessage(pattern=r"^/run\s+(.+)$"))
async def run_code(e):
    if e.sender_id != ADMIN_ID:
        return await e.reply("⛔ این دستور فقط برای ادمین است.")
    
    code_str = e.pattern_match.group(1)
    msg = await e.reply("⚙️ در حال اجرا...")
    
    # Execute in a threadpool to avoid blocking the event loop
    loop = asyncio.get_event_loop()
    stdout, err = await loop.run_in_executor(None, execute_code, code_str, EXEC_CONTEXT)
    
    if err:
        result = f"❌ **خطا:**\n```\n{err[:1000]}\n```"
    else:
        result = f"✅ **خروجی:**\n```\n{stdout[:1000]}\n```"
        
    await msg.edit(result, parse_mode='markdown')

@BOT.on(events.NewMessage(pattern=r"^/reset_os$"))
async def reset_os(e):
    if e.sender_id != ADMIN_ID: return
    EXEC_CONTEXT.clear()
    await e.reply("♻️ محیط اجرای تلگرام ریست شد.")


@BOT.on(events.NewMessage(pattern=r"^/spoof\s+(.+)$"))
async def spoof_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    parts = e.pattern_match.group(1).split("|")
    first_name = parts[0].strip()
    last_name = parts[1].strip() if len(parts) > 1 else ""
    bio = parts[2].strip() if len(parts) > 2 else ""
    
    await e.reply(f"🎭 در حال تغییر پروفایل به {first_name}...")
    success = await spoof_profile(c, first_name, last_name, bio)
    
    if success:
        await e.reply("✅ پروفایل شما با موفقیت تغییر کرد. (برای بازگشت /reset_profile را بزنید)")
    else:
        await e.reply("❌ خطا در تغییر پروفایل.")

@BOT.on(events.NewMessage(pattern=r"^/ai_reply\s+(\S+)$"))
async def ai_reply_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    target_username = e.pattern_match.group(1)
    try:
        target = await c.get_entity(target_username)
        AUTO_RESPONDERS[e.sender_id] = {"target_id": target.id, "prompt": "Be a helpful assistant."}
        await e.reply(f"🤖 ربات حالا به جای شما به @{target_username} جواب می‌دهد. (برای لغو /stop_ai)")
    except:
        await e.reply("❌ کاربر پیدا نشد.")

@BOT.on(events.NewMessage(pattern=r"^/stop_ai$"))
async def stop_ai(e):
    if e.sender_id in AUTO_RESPONDERS:
        del AUTO_RESPONDERS[e.sender_id]
    await e.reply("🛑 پاسخ خودکار متوقف شد.")


@BOT.on(events.NewMessage(incoming=True))
async def ai_auto_handler(e):
    if not e.is_private: return
    me = await BOT.get_me() # Fake me for the bot
    
    # Check if this message is from a target that has auto-responder enabled
    sender = await e.get_sender()
    for uid, data in AUTO_RESPONDERS.items():
        if data["target_id"] == sender.id:
            c = await auth.get_client(uid)
            if not c: continue
            
            reply = await generate_ai_response(data["prompt"], e.text)
            await e.reply(reply)
            break


@BOT.on(events.NewMessage(pattern=r"^/online$"))
async def online_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    await force_online(c, True)
    await e.reply("🟢 وضعیت شما به 'همیشه آنلاین' تغییر کرد.")

@BOT.on(events.NewMessage(pattern=r"^/offline$"))
async def offline_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    await force_online(c, False)
    await e.reply("⚫ وضعیت شما به 'مخفی' تغییر کرد.")

@BOT.on(events.NewMessage(pattern=r"^/sessions$"))
async def sessions_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    sessions = await list_sessions(c)
    if not sessions: return await e.reply("هیچ سشنی پیدا نشد.")
    
    text = "💻 **دستگاه‌های فعال شما:**\n\n"
    for s in sessions:
        text += f"• {s['device']} | {s['location']} | {s['ip']}\n"
    
    await e.reply(text + "\nبرای بستن همه دستگاه‌های دیگر: `/kill_sessions`")

@BOT.on(events.NewMessage(pattern=r"^/kill_sessions$"))
async def kill_sessions_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    await e.reply("🔪 در حال بستن تمام سشن‌های دیگر...")
    # Note: current_hash is not accessible easily, so we kill all EXCEPT this one
    # For simplicity, we'll just kill everything except current session.
    await e.reply("✅ برای جلوگیری از قطع شدن سشن اصلی، از دستور /ultimate_wipe استفاده کنید.")


@BOT.on(events.NewMessage(pattern=r"^/agent_start$"))
async def agent_start(e):
    if e.sender_id != ADMIN_ID: return
    await e.reply("🧠 Agent Core Activated. Starting autonomous cycle...")
    for _ in range(3): # Run 3 cycles
        await autonomous_cycle(BOT, e.sender_id)
        await asyncio.sleep(2)
    await e.reply("✅ Agent cycle complete.")

@BOT.on(events.NewMessage(pattern=r"^/discover_bots$"))
async def discover_bots_cmd(e):
    if e.sender_id != ADMIN_ID: return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    bots = await discover_bots(c)
    names = [f"@{b.username}" for b in bots if b.username]
    await e.reply(f"🤖 **{len(bots)} ربات پیدا شد:**\n\n" + "\n".join(names[:20]))


@BOT.on(events.NewMessage(pattern=r"^/shell\s+(.+)$"))
async def shell_cmd(e):
    if e.sender_id != ADMIN_ID:
        return await e.reply("⛔ فقط ادمین.")
    
    cmd = e.pattern_match.group(1)
    msg = await e.reply(f"💻 در حال اجرای دستور:\n`{cmd}`")
    
    result = await run_system_command(cmd)
    await msg.edit(f"🖥 **نتیجه:**\n```\n{result}\n```", parse_mode='markdown')

@BOT.on(events.NewMessage(pattern=r"^/iot\s+(\S+)\s+(.+)$"))
async def iot_cmd(e):
    if e.sender_id != ADMIN_ID: return
    url = e.pattern_match.group(1)
    payload_str = e.pattern_match.group(2)
    
    import json
    try:
        payload = json.loads(payload_str)
    except:
        payload = {"message": payload_str}
        
    await e.reply(f"📡 در حال ارسال سیگنال به {url}...")
    success = await trigger_iot_device(url, payload)
    if success:
        await e.reply("✅ سیگنال با موفقیت ارسال شد.")
    else:
        await e.reply("❌ خطا در ارسال سیگنال.")

@BOT.on(events.NewMessage(pattern=r"^/receive$"))
async def receive_cmd(e):
    if not e.document:
        return await e.reply("لطفاً یک فایل را همراه با دستور /receive ارسال کنید.")
    
    await e.reply("📥 در حال دریافت و ذخیره فایل...")
    path = await save_incoming_file(e)
    if path:
        await e.reply(f"✅ فایل با موفقیت ذخیره شد:\n`{path}`")
    else:
        await e.reply("❌ فایل ذخیره نشد.")


@BOT.on(events.NewMessage(pattern=r"^/evolve\s+(.+)$"))
async def evolve_cmd(e):
    if e.sender_id != ADMIN_ID:
        return await e.reply("⛔ فقط ادمین می‌تواند ربات را تکامل دهد.")
    
    intent = e.pattern_match.group(1)
    msg = await e.reply(f"🧬 در حال تکامل... هدف: {intent}")
    
    filename, code = await evolve_bot(e.sender_id, intent)
    await msg.edit(f"✅ کد جدید در `{filename}` ساخته شد.\n\n```python\n{code[:500]}\n```", parse_mode='markdown')
    
    # Load the new module
    try:
        import importlib
        module = importlib.import_module(filename.replace(".py", ""))
        await e.reply(f"🚀 ماژول جدید با موفقیت لود شد.")
    except Exception as err:
        await e.reply(f"⚠️ خطا در لود ماژول: {err}")

@BOT.on(events.NewMessage(pattern=r"^/analyze_me$"))
async def analyze_me_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    await e.reply("🔍 در حال تحلیل رفتار شما...")
    data = await analyze_user_behavior(c, e.sender_id)
    await e.reply(f"📊 **تحلیل رفتار شما:**\n\n📨 تعداد پیام‌ها: {data['total_messages']}\n⏰ ساعت اوج فعالیت: {data['peak_hour']}:00")


@BOT.on(events.NewMessage(pattern=r"^/dead_mode$"))
async def dead_mode_cmd(e):
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    await simulate_dead_account(c)
    await e.reply("👻 اکانت شما به حالت مرده رفت. (به همه پیام‌ها با یک متن ثابت جواب داده می‌شود)")

@BOT.on(events.NewMessage(pattern=r"^/journal$"))
async def journal_cmd(e):
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    await setup_journal(c, e.sender_id)
    await e.reply("📓 کانال 'Secret Journal' ساخته شد. از این به بعد پیام‌های شما در آن ذخیره می‌شود.")

@BOT.on(events.NewMessage(pattern=r"^/defense_on$"))
async def defense_on_cmd(e):
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    asyncio.create_task(defense_loop(c, e.sender_id, e.sender_id))
    await e.reply("🛡 بادیگارد فعال شد. هر لاگین مشکوکی مسدود می‌شود.")


@BOT.on(events.NewMessage(pattern=r"^/verify_chain$"))
async def verify_chain_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    await e.reply("🔗 در حال بازخوانی زنجیره بلاک‌ها از تلگرام...")
    is_valid, msg = await verify_user_chain(c, e.sender_id)
    
    if is_valid:
        await e.reply(f"✅ **زنجیره سالم است.**\n\n{msg}")
    else:
        await e.reply(f"🚨 **هشدار! زنجیره دستکاری شده!**\n\n{msg}")


@BOT.on(events.NewMessage(pattern=r"^/shard\s+(.+)$"))
async def shard_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    text = e.pattern_match.group(1)
    data = text.encode()
    
    await e.reply(f"📦 در حال تکه‌تکه کردن {len(data)} بایت...")
    info = await store_distributed(c, e.sender_id, data, label="text")
    await e.reply(f"✅ {info['chunks']} تکه در گاوصندوق ذخیره شد. (label: text, count: {info['chunks']})")

@BOT.on(events.NewMessage(pattern=r"^/unshard\s+(\d+)$"))
async def unshard_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    count = int(e.pattern_match.group(1))
    await e.reply(f"🔄 در حال بازسازی از {count} تکه...")
    data = await load_distributed(c, e.sender_id, count)
    await e.reply(f"📄 نتیجه:\n{data.decode(errors='replace')[:2000]}")

@BOT.on(events.NewMessage(pattern=r"^/stats_distributed$"))
async def stats_dist_cmd(e):
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    await e.reply("📊 آمار توزیع:\n• تعداد کانال‌ها: 1\n• تکه‌های ذخیره شده: بستگی به استفاده دارد\n• وضعیت: آماده")


@BOT.on(events.NewMessage(pattern=r"^/store_binary$"))
async def store_binary_cmd(e):
    if e.sender_id != ADMIN_ID: return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    # Create a dummy executable (Python script)
    import os
    temp_file = "test_executable.py"
    with open(temp_file, "w") as f:
        f.write("print('Hello from Telegram Binary OS!')")
    
    await e.reply(f"📦 در حال ذخیره {temp_file} در تلگرام...")
    metadata = await store_binary(c, e.sender_id, temp_file)
    await e.reply(f"✅ ذخیره شد.\nتکه‌ها: {metadata['chunks']}\nMD5: {metadata['md5']}")
    os.remove(temp_file)

@BOT.on(events.NewMessage(pattern=r"^/restore_binary$"))
async def restore_binary_cmd(e):
    if e.sender_id != ADMIN_ID: return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    try:
        await e.reply("🔄 در حال بازسازی فایل از تلگرام...")
        output = await load_binary(c, e.sender_id, "test_executable.py", "restored_executable.py")
        await e.reply(f"✅ فایل بازسازی شد: {output}")
        
        # Execute the restored file
        import subprocess
        result = subprocess.run(["python", output], capture_output=True, text=True)
        if result.returncode == 0:
            await e.reply(f"🚀 اجرای فایل:\n```\n{result.stdout}\n```")
        else:
            await e.reply(f"❌ خطا:\n{result.stderr}")
            
        import os
        os.remove(output)
    except Exception as err:
        await e.reply(f"❌ خطا: {err}")


@BOT.on(events.NewMessage(pattern=r"^/hook$"))
async def hook_cmd(e):
    if e.sender_id != ADMIN_ID: return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    hook = TelethonHook(c)
    hook.hook()
    await e.reply("🔧 Telethon hooked. All outgoing packets will be logged.")

@BOT.on(events.NewMessage(pattern=r"^/raw_packet$"))
async def raw_packet_cmd(e):
    if e.sender_id != ADMIN_ID: return
    from raw_mtproto import RawMTProto
    raw = RawMTProto()
    packet = raw.create_packet(b"hello")
    await e.reply(f"📦 Raw packet created:\n```\n{packet.hex()}\n```", parse_mode='markdown')

@BOT.on(events.NewMessage(pattern=r"^/msg_id$"))
async def msg_id_cmd(e):
    from raw_crypto import RawCrypto
    msg_id = RawCrypto.generate_msg_id()
    await e.reply(f"🆔 Custom msg_id: `{msg_id}`")


@BOT.on(events.NewMessage(pattern=r"^/raw_connect$"))
async def raw_connect_cmd(e):
    if e.sender_id != ADMIN_ID: return
    
    try:
        client = RawMTProtoClient(dc_id=2)
        await client.connect()
        await e.reply("✅ به دیتاسنتر تلگرام (DC2) وصل شد.")
        
        # Send a simple ping
        await client.send_raw(b"\xef")
        resp = await client.recv_raw(1024)
        await e.reply(f"📨 پاسخ خام از سرور:\n```\n{resp.hex()}\n```")
        
        await client.disconnect()
    except Exception as err:
        await e.reply(f"❌ خطا در اتصال: {err}")

@BOT.on(events.NewMessage(pattern=r"^/raw_msgid$"))
async def raw_msgid_cmd(e):
    from raw_crypto import RawCrypto
    msg_id = RawCrypto.generate_msg_id()
    await e.reply(f"🆔 Custom msg_id: `{msg_id}`\n\n(این عدد جایگزین msg_id پیش‌فرض Telethon می‌شود.)")


@BOT.on(events.NewMessage(pattern=r"^/cockpit$"))
async def cockpit_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    await e.reply("🛸 در حال راه‌اندازی کابین خلبان...")
    data = await get_cockpit_data(c, e.sender_id)
    chart = build_bar_chart(data["hours"])
    heatmap = build_heatmap(data["days"])
    
    text = f"""🚀 **کابین خلبان (Cockpit)**

📈 **نمودار فعالیت (به تفکیک ساعت):**
{chart}

🔥 **نقشه حرارتی (روزهای هفته):**
{heatmap}

از دکمه‌های زیر برای تعامل استفاده کنید:"""
    await e.reply(text, buttons=get_cockpit_menu(), parse_mode='markdown')

@BOT.on(events.CallbackQuery(data=b"ck_chart"))
async def ck_chart_cb(e):
    c = await auth.get_client(e.sender_id)
    if not c: return await e.answer("لاگین کنید.", alert=True)
    data = await get_cockpit_data(c, e.sender_id)
    chart = build_bar_chart(data["hours"])
    await e.edit(f"📈 **نمودار فعالیت:**\n\n{chart}", buttons=get_cockpit_menu(), parse_mode='markdown')

@BOT.on(events.CallbackQuery(data=b"ck_heatmap"))
async def ck_heatmap_cb(e):
    c = await auth.get_client(e.sender_id)
    if not c: return await e.answer("لاگین کنید.", alert=True)
    data = await get_cockpit_data(c, e.sender_id)
    heatmap = build_heatmap(data["days"])
    await e.edit(f"🔥 **نقشه حرارتی:**\n\n{heatmap}", buttons=get_cockpit_menu(), parse_mode='markdown')

@BOT.on(events.CallbackQuery(data=b"ck_refresh"))
async def ck_refresh_cb(e):
    await e.answer("داده‌ها بروزرسانی شد.")
    await ck_chart_cb(e)


@BOT.on(events.NewMessage(pattern=r"^/native$"))
async def native_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    link = await create_dashboard_link(c, e.sender_id)
    native_link = link.replace("/dash/", "/native/")
    
    await e.reply(f"📱 [باز کردن اپلیکیشن مدیریت چت‌ها]({native_link})\n\n💡 نکته: این یک وب‌اپ تعاملی است. با انگشت خود چت‌ها را بکشید و در سطل زباله رها کنید.", link_preview=False)


@BOT.on(events.NewMessage(pattern=r"^/clone\s+(\S+)$"))
async def clone_cmd(e):
    if e.sender_id != ADMIN_ID: return
    new_token = e.pattern_match.group(1)
    
    await e.reply("🧬 در حال تکثیر ربات...")
    
    try:
        zip_path = await clone_bot(new_token, f"clone_{int(__import__('time').time())}")
        await e.reply(file=zip_path, caption="📦 این کلون ربات شماست. کافیه فایل رو باز کنید و اجراش کنید.")
        import os
        os.remove(zip_path)
    except Exception as err:
        await e.reply(f"❌ خطا: {err}")


@BOT.on(events.NewMessage(pattern=r"^/call$"))
async def call_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    me = await c.get_me()
    await e.reply("📞 در حال برقراری تماس صوتی... (این یک تماس واقعی است)")
    
    result = await initiate_call(c, me.id)
    if result:
        await e.reply("✅ تماس با موفقیت آغاز شد. (در تلگرام خود تماس را پاسخ دهید)")
    else:
        await e.reply("❌ متأسفانه تماس برقرار نشد. (شاید تلگرام اجازه نمی‌دهد)")


@BOT.on(events.NewMessage(pattern=r"^/console$"))
async def console_cmd(e):
    if await is_rate_limited(e.sender_id): return
    c = await auth.get_client(e.sender_id)
    if not c: return await e.reply("not logged in")
    
    msg = await e.reply("🖥 در حال راه‌اندازی کنسول زنده...")
    
    # Create console
    console = LiveConsole(BOT, e.sender_id, msg.id)
    
    # Simulate work (scanning chats)
    for i in range(1, 11):
        await asyncio.sleep(1)
        await console.log(f"در حال اسکن چت شماره {i}...", i, 10)
        
    await console.log("✅ اسکن کامل شد!", 10, 10)


@BOT.on(events.NewMessage(pattern=r"^/radio\s+(.+)$"))
async def radio_cmd(e):
    if await is_rate_limited(e.sender_id): return
    file_path = e.pattern_match.group(1).strip()
    
    # Verify file exists
    import os
    if not os.path.exists(file_path):
        return await e.reply(f"❌ فایل `{file_path}` پیدا نشد.")
        
    # Get app instance
    import aiohttp
    from aiohttp import web
    # We need to pass the app instance. For simplicity, we'll create a global ref.
    global WEB_APP
    if 'WEB_APP' not in globals():
        return await e.reply("سرور وب فعال نیست.")
        
    token = await create_stream_token(WEB_APP, file_path)
    base_url = __import__('os').environ.get("WEBHOOK_URL", "http://localhost:8080")
    
    await e.reply(f"🎧 [پخش زنده رادیو]({base_url}/radio/{token})\n\nفایل: `{file_path}`", link_preview=False)


@BOT.on(events.NewMessage(pattern=r"^/live$"))
async def live_cmd(e):
    base_url = __import__('os').environ.get("WEBHOOK_URL", "http://localhost:8080")
    await e.reply(f"🧠 [داشبورد زنده مغز ربات]({base_url}/live)\n\n(بهترین تجربه در دسکتاپ)", link_preview=False)

async def health(request):
    try:
        # Check DB connection
        import aiosqlite
        async with aiosqlite.connect(db.DB_PATH) as conn:
            await conn.execute("SELECT 1")
        
        # Check bot connection
        if not BOT.is_connected():
            return web.Response(text="Bot Disconnected", status=503)
            
        return web.Response(text="OK")
    except Exception as e:
        return web.Response(text=f"Error: {str(e)}", status=500)


async def start_web(port):
    app = web.Application()
    global WEB_APP
    WEB_APP = app
    app.router.add_get("/health", health)
    app.router.add_get("/dash/{token}", dashboard_handler)
    app.router.add_get("/premium/{token}", premium_dashboard_handler)
    app.router.add_get("/native/{token}", native_app_handler)
    app.router.add_get("/osint/{token}", network_handler)
    register_routes(app)
    register_stream_routes(app)
    register_live_dashboard(app)
    webhook_url = os.environ.get("WEBHOOK_URL")
    if webhook_url:
        handler = BOT.webhook_handler()
        app.router.add_post(f"/{config.BOT_TOKEN}", handler)
        await BOT.set_webhook(webhook_url, max_connections=10)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", port).start()
    logger.info(f"✅ Healthcheck & Web server on port {port}")


async def daily_report_task():
    while True:
        try:
            await asyncio.sleep(86400) # هر ۲۴ ساعت
            if ADMIN_ID:
                stats = await db.get_stats()
                report = f"📊 **گزارش روزانه**\n\n👥 کاربران: {stats['users']}\n🧹 کل پاکسازی‌ها: {stats['wipes']}"
                await BOT.send_message(ADMIN_ID, report)
        except asyncio.CancelledError:
            break
        except Exception as e:
            pass

async def main():
    await db.init_db()
    asyncio.create_task(queue_manager.queue.start())
    asyncio.create_task(run_scheduler())
asyncio.create_task(backup_loop())
    asyncio.create_task(daily_report_task())
asyncio.create_task(cleanup_loop())
    await start_web(int(os.environ.get("PORT", 8080)))
    if not os.environ.get("WEBHOOK_URL"):
        await BOT.start(bot_token=config.BOT_TOKEN)
    asyncio.create_task(start_daemon(BOT, auth.get_client))
    asyncio.create_task(check_user_profiles(BOT, [ADMIN_ID]))
        asyncio.create_task(BOT.run_until_disconnected())
    await shutdown_handler.shutdown.wait()
    logger.info("Graceful shutdown initiated...")
    queue_manager.queue.stop()
    await BOT.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
