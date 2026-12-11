import os, asyncio
os.environ["SESSION_SECRET"] = "test-secret-123"
from utils.crypto import SessionCrypto
import db

def test_crypto():
    c = SessionCrypto()
    d = b"secret"
    assert c.decrypt(c.encrypt(d)) == d

async def test_db():
    await db.init_db()
    await db.set_meta(1, {"name": "test"})
    assert (await db.get_meta(1))["name"] == "test"
    await db.del_meta(1)
    assert await db.get_meta(1) is None
    await db.set_state(2, {"phone": "+1", "stage": "code"})
    assert (await db.get_state(2))["stage"] == "code"
    await db.del_state(2)
