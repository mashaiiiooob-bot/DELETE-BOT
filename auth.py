from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError, PhoneCodeInvalidError, PhoneCodeExpiredError, FloodWaitError
import config, session_store as store

async def begin(uid, phone):
    sp = store.session_path(uid)
    store.decrypt_session(uid)
    c = TelegramClient(sp, config.API_ID, config.API_HASH)
    await c.connect()
    
    if await c.is_user_authorized():
        me = await c.get_me()
        await store.set_meta(uid, {"id": me.id, "phone": phone, "username": me.username, "name": me.first_name})
        store.encrypt_session(uid)
        await c.disconnect()
        return {"ok": True, "already": True, "me": me}
        
    try:
        await c.send_code_request(phone)
    except FloodWaitError as e:
        await c.disconnect()
        return {"ok": False, "error": f"floodwait {e.seconds}s"}
        
    await store.set_state(uid, phone, "code")
    store.encrypt_session(uid)
    await c.disconnect()
    return {"ok": True, "already": False}

async def submit_code(uid, code):
    st = store.get_state(uid)
    if not st or st["stage"] != "code":
        return {"ok": False, "error": "لطفا دوباره /login بزنید."}
        
    sp = store.session_path(uid)
    store.decrypt_session(uid)
    c = TelegramClient(sp, config.API_ID, config.API_HASH)
    await c.connect()
    
    try:
        await c.sign_in(phone=st["phone"], code=code)
    except SessionPasswordNeededError:
        await store.set_state(uid, st["phone"], "password")
        store.encrypt_session(uid)
        await c.disconnect()
        return {"ok": True, "need_password": True}
    except PhoneCodeInvalidError:
        store.encrypt_session(uid)
        await c.disconnect()
        return {"ok": False, "error": "کد نامعتبر است."}
    except PhoneCodeExpiredError:
        await store.del_state(uid)
        store.encrypt_session(uid)
        await c.disconnect()
        return {"ok": False, "error": "کد منقضی شده است. /login کنید."}
    except Exception as e:
        store.encrypt_session(uid)
        await c.disconnect()
        return {"ok": False, "error": str(e)}
        
    me = await c.get_me()
    await store.set_meta(uid, {"id": me.id, "phone": st["phone"], "username": me.username, "name": me.first_name})
    await store.del_state(uid)
    store.encrypt_session(uid)
    await c.disconnect()
    return {"ok": True, "done": True, "me": me}

async def submit_password(uid, password):
    st = store.get_state(uid)
    if not st or st["stage"] != "password":
        return {"ok": False, "error": "لطفا دوباره تلاش کنید."}
        
    sp = store.session_path(uid)
    store.decrypt_session(uid)
    c = TelegramClient(sp, config.API_ID, config.API_HASH)
    await c.connect()
    
    try:
        await c.sign_in(password=password)
    except Exception as e:
        store.encrypt_session(uid)
        await c.disconnect()
        return {"ok": False, "error": str(e)}
        
    me = await c.get_me()
    await store.set_meta(uid, {"id": me.id, "phone": st["phone"], "username": me.username, "name": me.first_name})
    await store.del_state(uid)
    store.encrypt_session(uid)
    await c.disconnect()
    return {"ok": True, "done": True, "me": me}

async def get_client(uid):
    if not await store.get_meta(uid):
        return None
    sp = store.session_path(uid)
    store.decrypt_session(uid)
    c = TelegramClient(sp, config.API_ID, config.API_HASH)
    await c.connect()
    if await c.is_user_authorized():
        return c
    return None

async def logout(uid):
    c = await get_client(uid)
    if c:
        try:
            await c.log_out()
        except:
            pass
        await c.disconnect()
    await store.del_meta(uid)
    await store.del_state(uid)
