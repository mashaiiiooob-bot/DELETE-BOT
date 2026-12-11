from telethon import TelegramClient
from telethon.errors import (SessionPasswordNeededError, PhoneCodeInvalidError,
                              PhoneCodeExpiredError, FloodWaitError, AuthKeyUnregisteredError)
import config, session_store as store
import os
proxy = os.environ.get('PROXY_URL')
from keep_alive import session_keepalive

async def begin(uid, phone, acc=""):
    sp=store.session_path(uid, acc); store.decrypt_session(uid)
    c=TelegramClient(sp, config.API_ID, config.API_HASH, proxy=proxy); await c.connect()
    if await c.is_user_authorized():
        me=await c.get_me()
        await store.set_meta(uid,{"id":me.id,"phone":phone,"username":me.username,"name":me.first_name})
        await store.del_state(uid); store.encrypt_session(uid)
        return {"ok":True,"already":True,"me":me}
    try: await c.send_code_request(phone)
    except FloodWaitError as e:
        await c.disconnect(); return {"ok":False,"error":f"floodwait {e.seconds}s"}
    await store.set_state(uid,phone,"code"); await c.disconnect()
    return {"ok":True,"already":False}

async def submit_code(uid, code):
    st=await store.get_state(uid)
    if not st or st["stage"]!="code": return {"ok":False,"error":"no pending login"}
    sp=store.session_path(uid); store.decrypt_session(uid)
    c=TelegramClient(sp, config.API_ID, config.API_HASH, proxy=proxy); await c.connect()
    try: await c.sign_in(st["phone"],code)
    except SessionPasswordNeededError:
        await store.set_state(uid,st["phone"],"password"); await c.disconnect(); store.encrypt_session(uid)
        return {"ok":True,"need_password":True}
    except PhoneCodeInvalidError:
        await c.disconnect(); store.encrypt_session(uid); return {"ok":False,"error":"invalid code"}
    except PhoneCodeExpiredError:
        await store.del_state(uid); await c.disconnect(); store.encrypt_session(uid); return {"ok":False,"error":"code expired"}
    except FloodWaitError as e:
        await c.disconnect(); store.encrypt_session(uid); return {"ok":False,"error":f"floodwait {e.seconds}s"}
    me=await c.get_me()
    await store.set_meta(uid,{"id":me.id,"phone":st["phone"],"username":me.username,"name":me.first_name})
    await store.del_state(uid); await c.disconnect(); store.encrypt_session(uid)
    return {"ok":True,"done":True,"me":me}

async def submit_password(uid, password):
    st=await store.get_state(uid)
    if not st or st["stage"]!="password": return {"ok":False,"error":"no password prompt"}
    sp=store.session_path(uid); store.decrypt_session(uid)
    c=TelegramClient(sp, config.API_ID, config.API_HASH, proxy=proxy); await c.connect()
    try: await c.sign_in(password=password)
    except Exception as e:
        await c.disconnect(); store.encrypt_session(uid); return {"ok":False,"error":str(e)}
    me=await c.get_me()
    await store.set_meta(uid,{"id":me.id,"phone":st["phone"],"username":me.username,"name":me.first_name})
    await store.del_state(uid); await c.disconnect(); store.encrypt_session(uid)
    return {"ok":True,"done":True,"me":me}

async def get_client(uid):
    if not await store.get_meta(uid): return None
    sp=store.session_path(uid); store.decrypt_session(uid)
    c=TelegramClient(sp, config.API_ID, config.API_HASH, proxy=proxy); await c.connect()
    if await c.is_user_authorized():
        asyncio.create_task(session_keepalive(c))
        return c
    return None

async def logout(uid):
    c=await get_client(uid)
    if c:
        try: await c.log_out()
        except: pass
        await c.disconnect()
    await store.del_meta(uid); await store.del_state(uid)
