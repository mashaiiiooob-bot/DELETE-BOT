import aiosqlite
import db
from telethon import Button

async def get_users_list():
    async with aiosqlite.connect(db.DB_PATH) as conn:
        async with conn.execute("SELECT bot_uid, meta FROM users") as cur:
            rows = await cur.fetchall()
            return [{"id": r[0], "name": __import__('json').loads(r[1]).get('name', 'Unknown')} for r in rows]

def get_admin_keyboard():
    return [
        [Button.inline("👥 لیست کاربران", b"admin_users"), Button.inline("📊 آمار کلی", b"admin_stats")],
        [Button.inline("🔙 بازگشت", b"dash_back")]
    ]
