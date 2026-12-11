import os, json
from utils.crypto import SessionCrypto
from utils.logger import logger
import db

SESSIONS_DIR="sessions"
os.makedirs(SESSIONS_DIR, exist_ok=True)
_crypto=SessionCrypto()

def session_path(uid, suffix=""): return os.path.join(SESSIONS_DIR,f"{uid}{suffix}")

async def get_meta(uid): return await db.get_meta(uid)
async def set_meta(uid,data): await db.set_meta(uid,data)
async def del_meta(uid):
    await db.del_meta(uid)
    sp=session_path(uid)+".session"
    if os.path.exists(sp): os.remove(sp)

async def get_state(uid): return await db.get_state(uid)
async def set_state(uid,phone,stage):
    await db.set_state(uid, {"phone":phone,"stage":stage})
async def del_state(uid): await db.del_state(uid)

def encrypt_session(uid):
    sp=session_path(uid)+".session"
    if os.path.exists(sp):
        with open(sp,"rb") as f: d=f.read()
        with open(sp,"wb") as f: f.write(_crypto.encrypt(d))
def decrypt_session(uid):
    sp=session_path(uid)+".session"
    if os.path.exists(sp):
        try:
            with open(sp,"rb") as f: d=f.read()
            with open(sp,"wb") as f: f.write(_crypto.decrypt(d))
        except Exception as e: logger.warning(f"decrypt {uid}: {e}")
