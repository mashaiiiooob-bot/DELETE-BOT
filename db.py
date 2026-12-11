import aiosqlite, asyncio, os
DB_PATH = "bot.db"
async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("CREATE TABLE IF NOT EXISTS users (uid INTEGER PRIMARY KEY, meta TEXT)")
        await db.execute("CREATE TABLE IF NOT EXISTS states (uid INTEGER PRIMARY KEY, state TEXT)")
        await db.commit()
async def get_meta(uid):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT meta FROM users WHERE uid=?", (uid,)) as cur:
            row = await cur.fetchone()
            return __import__("json").loads(row[0]) if row else None
async def set_meta(uid, meta):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR REPLACE INTO users (uid, meta) VALUES (?, ?)", (uid, __import__("json").dumps(meta)))
        await db.commit()
async def del_meta(uid):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM users WHERE uid=?", (uid,))
        await db.commit()
async def get_state(uid):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT state FROM states WHERE uid=?", (uid,)) as cur:
            row = await cur.fetchone()
            return __import__("json").loads(row[0]) if row else None
async def set_state(uid, state):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR REPLACE INTO states (uid, state) VALUES (?, ?)", (uid, __import__("json").dumps(state)))
        await db.commit()
async def del_state(uid):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM states WHERE uid=?", (uid,))
        await db.commit()
