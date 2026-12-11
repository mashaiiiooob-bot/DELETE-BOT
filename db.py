import aiosqlite, json
DB_PATH = "bot.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("CREATE TABLE IF NOT EXISTS users (uid INTEGER PRIMARY KEY, meta TEXT)")
        await db.execute("CREATE TABLE IF NOT EXISTS states (uid INTEGER PRIMARY KEY, state TEXT)")
        await db.execute("CREATE TABLE IF NOT EXISTS logs (id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, action TEXT, status TEXT, ts DATETIME DEFAULT CURRENT_TIMESTAMP)")
        await db.commit()

async def get_meta(uid):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT meta FROM users WHERE uid=?", (uid,)) as cur:
            row = await cur.fetchone()
            return json.loads(row[0]) if row else None

async def set_meta(uid, meta):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR REPLACE INTO users (uid, meta) VALUES (?, ?)", (uid, json.dumps(meta)))
        await db.commit()

async def del_meta(uid):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM users WHERE uid=?", (uid,))
        await db.commit()

async def get_state(uid):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT state FROM states WHERE uid=?", (uid,)) as cur:
            row = await cur.fetchone()
            return json.loads(row[0]) if row else None

async def set_state(uid, state):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR REPLACE INTO states (uid, state) VALUES (?, ?)", (uid, json.dumps(state)))
        await db.commit()

async def del_state(uid):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM states WHERE uid=?", (uid,))
        await db.commit()

async def add_log(uid, action, status="ok"):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO logs (uid, action, status) VALUES (?, ?, ?)", (uid, action, status))
        await db.commit()

async def get_stats():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*) FROM users") as cur:
            total_users = (await cur.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM logs WHERE action='wipe'") as cur:
            total_wipes = (await cur.fetchone())[0]
    return {"users": total_users, "wipes": total_wipes}
