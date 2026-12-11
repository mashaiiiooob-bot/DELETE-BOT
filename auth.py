import asyncio
from telethon import TelegramClient
from telethon.errors import (SessionPasswordNeededError, PhoneCodeInvalidError, PhoneCodeExpiredError, FloodWaitError)
import config
import session_store as store
STATE = {}
def get(uid): return STATE.get(uid)
def clear(uid): STATE.pop(uid, None)
async def begin(uid, phone):
    sp = store.session_path(uid)
    client = TelegramClient(sp, config.API_ID, config.API_HASH)
    await client.connect()
    if await client.is_user_authorized():
        me = await client.get_me()
        store.set_meta(uid, {"id": me.id, "phone": phone, "username": me.username, "name": me.first_name})
        STATE[uid] = {"client": client, "stage": "done"}
        return {"ok": True, "already": True, "me": me}
    try:
        await client.send_code_request(phone)
    except FloodWaitError as e:
        await client.disconnect()
        return {"ok": False, "error": f"floodwait {e.seconds}s"}
    STATE[uid] = {"client": client, "phone": phone, "stage": "code"}
    return {"ok": True, "already": False}
async def submit_code(uid, code):
    st = STATE.get(uid)
    if not st or st["stage"] != "code": return {"ok": False, "error": "no pending login"}
    client = st["client"]
    try:
        await client.sign_in(st["phone"], code)
    except SessionPasswordNeededError:
        st["stage"] = "password"; return {"ok": True, "need_password": True}
    except PhoneCodeInvalidError: return {"ok": False, "error": "invalid code"}
    except PhoneCodeExpiredError: return {"ok": False, "error": "code expired, /login again"}
    except FloodWaitError as e: return {"ok": False, "error": f"floodwait {e.seconds}s"}
    me = await client.get_me()
    store.set_meta(uid, {"id": me.id, "phone": st["phone"], "username": me.username, "name": me.first_name})
    st["stage"] = "done"
    return {"ok": True, "done": True, "me": me}
async def submit_password(uid, password):
    st = STATE.get(uid)
    if not st or st["stage"] != "password": return {"ok": False, "error": "no password prompt"}
    client = st["client"]
    try:
        await client.sign_in(password=password)
    except Exception as e: return {"ok": False, "error": str(e)}
    me = await client.get_me()
    store.set_meta(uid, {"id": me.id, "phone": st["phone"], "username": me.username, "name": me.first_name})
    st["stage"] = "done"
    return {"ok": True, "done": True, "me": me}
async def get_client(uid):
    st = STATE.get(uid)
    if st and st.get("stage") == "done":
        c = st["client"]
        if not c.is_connected(): await c.connect()
        return c
    meta = store.get_meta(uid)
    if not meta: return None
    sp = store.session_path(uid)
    client = TelegramClient(sp, config.API_ID, config.API_HASH)
    await client.connect()
    if await client.is_user_authorized():
        STATE[uid] = {"client": client, "stage": "done"}
        return client
    return None
async def logout(uid):
    st = STATE.get(uid)
    if st and st.get("client"):
        try: await st["client"].log_out()
        except Exception: pass
    clear(uid); store.del_meta(uid)
