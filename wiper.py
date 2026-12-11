import asyncio
import config
from telethon.errors import FloodWaitError
from telethon.tl.functions.channels import LeaveChannelRequest
from telethon.tl.functions.contacts import BlockRequest, GetContactsRequest, DeleteContactsRequest
from telethon.tl.functions.messages import DeleteHistoryRequest, DeleteChatUserRequest
from telethon.tl.types import Channel, Chat, User
from utils.logger import logger

SKIP_IDS = {777000}

async def _call(coro_factory, label, sem):
    async with sem:
        for attempt in range(config.MAX_RETRIES):
            try:
                await coro_factory()
                await asyncio.sleep(config.BASE_DELAY)
                return True, None
            except FloodWaitError as e:
                await asyncio.sleep(e.seconds + 2 + attempt * 1.5)
            except Exception as e:
                return False, str(e)
        return False, "retries exhausted"

import json, os
CACHE_FILE = "inventory_cache.json"

async def inventory(client):
    try:
        dialogs = await client.get_dialogs()
        data = [{"kind": type(d.entity).__name__, "id": d.id, "name": d.name or "(no name)", "is_bot": isinstance(d.entity, User) and getattr(d.entity, "bot", False)} for d in dialogs]
        # ذخیره کش برای مواقع ضروری
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        return data
    except Exception as e:
        # اگه نتونست به تلگرام وصل شه، از کش می‌خونه
        if os.path.exists(CACHE_FILE):
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        raise e

async def wipe(client, me_id, progress=None, keyword_filter=None):
    dialogs = await client.get_dialogs()
    targets = [d for d in dialogs if d.id not in SKIP_IDS and d.id != me_id]
    if keyword_filter:
        targets = [d for d in targets if keyword_filter.lower() in (d.name or '').lower()]
    sem = asyncio.Semaphore(config.CONCURRENCY)
    stats = {"ok": 0, "fail": 0, "skip": len(dialogs) - len(targets), "blocked": 0, "deleted_chats": 0}
    done, lock = 0, asyncio.Lock()

    async def handle(d):
        nonlocal done
        ent, name = d.entity, (d.name or "(no name)")
        
        # گروه‌های معمولی که خودت ساختی
        if isinstance(ent, Chat):
            # اگه مالک گروهی، کل گروه رو پاک کن
            try:
                await client(DeleteChatUserRequest(chat_id=ent.id, user_id=me_id))
                async with lock: stats["deleted_chats"] += 1
                ok, err = True, None
                action = "deleted owned group"
            except:
                ok, err = await _call(lambda: client.delete_dialog(ent), f"group:{name}", sem)
                action = "deleted group"
                
        # کانال‌ها و سوپرگروه‌ها
        elif isinstance(ent, Channel):
            try:
                await client(LeaveChannelRequest(ent))
                ok, err = True, None
                action = "left channel"
            except Exception as e:
                ok, err = False, str(e)
                action = "fail leave"
                
        # پی‌وی و ربات‌ها
        else:
            if config.BLOCK_BOTS and isinstance(ent, User) and getattr(ent, "bot", False):
                bok, _ = await _call(lambda: client(BlockRequest(id=ent)), f"block:{name}", sem)
                if bok:
                    async with lock: stats["blocked"] += 1
            ok, err = await _call(lambda: client(DeleteHistoryRequest(peer=ent, max_id=0, just_clear=False, revoke=True)), f"delpm:{name}", sem)
            action = "deleted pm"
            
        async with lock:
            done += 1
            stats["ok" if ok else "fail"] += 1
            if progress and (done % 5 == 0 or done == len(targets)):
                await progress(done, len(targets), name, stats)

    await asyncio.gather(*(handle(d) for d in targets))

    # پاک کردن مخاطبین
    try:
        contacts = await client(GetContactsRequest(hash=0))
        if contacts.users:
            contact_ids = [c.id for c in contacts.users]
            await client(DeleteContactsRequest(id=contact_ids))
    except Exception as e:
        logger.error(f"Failed to delete contacts: {e}")

    return stats
