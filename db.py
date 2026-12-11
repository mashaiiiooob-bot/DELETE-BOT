import aiosqlite, json
DB_PATH = "bot.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, bot_uid INTEGER, tg_uid INTEGER, meta TEXT, UNIQUE(bot_uid, tg_uid))")
        await db.execute("CREATE TABLE IF NOT EXISTS states (uid INTEGER PRIMARY KEY, state TEXT)")
        await db.execute("CREATE TABLE IF NOT EXISTS logs (id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, action TEXT, status TEXT, ts DATETIME DEFAULT CURRENT_TIMESTAMP)
        await db.execute("CREATE TABLE IF NOT EXISTS settings (uid INTEGER PRIMARY KEY, lang TEXT DEFAULT 'fa')")")
        await db.commit()

async def get_meta(bot_uid, tg_uid=None):
    async with aiosqlite.connect(DB_PATH) as db:
        if tg_uid:
            q = "SELECT meta FROM users WHERE bot_uid=? AND tg_uid=?"
            args = (bot_uid, tg_uid)
        else:
            q = "SELECT meta FROM users WHERE bot_uid=? ORDER BY id DESC LIMIT 1"
            args = (bot_uid,)
        async with db.execute(q, args) as cur:
            row = await cur.fetchone()
            return json.loads(row[0]) if row else None

async def set_meta(bot_uid, meta):
    async with aiosqlite.connect(DB_PATH) as db:
        tg_uid = meta.get("id")
        await db.execute("INSERT OR REPLACE INTO users (bot_uid, tg_uid, meta) VALUES (?, ?, ?)", (bot_uid, tg_uid, json.dumps(meta)))
        await db.commit()

async def del_meta(bot_uid, tg_uid=None):
    async with aiosqlite.connect(DB_PATH) as db:
        if tg_uid:
            await db.execute("DELETE FROM users WHERE bot_uid=? AND tg_uid=?", (bot_uid, tg_uid))
        else:
            await db.execute("DELETE FROM users WHERE bot_uid=?", (bot_uid,))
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

async def get_lang(uid):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT lang FROM settings WHERE uid=?", (uid,)) as cur:
            row = await cur.fetchone()
            return row[0] if row else "fa"

async def set_lang(uid, lang):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR REPLACE INTO settings (uid, lang) VALUES (?, ?)", (uid, lang))
        await db.commit()
