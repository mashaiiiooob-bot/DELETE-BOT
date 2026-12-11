import aiosqlite, json
DB_PATH = "bot.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, bot_uid INTEGER, tg_uid INTEGER, meta TEXT, UNIQUE(bot_uid, tg_uid))")
        await db.execute("CREATE TABLE IF NOT EXISTS states (uid INTEGER PRIMARY KEY, state TEXT)")
        await db.execute("CREATE TABLE IF NOT EXISTS logs (id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, action TEXT, status TEXT, ts DATETIME DEFAULT CURRENT_TIMESTAMP)")
        await db.execute("CREATE TABLE IF NOT EXISTS settings (uid INTEGER PRIMARY KEY, lang TEXT DEFAULT 'fa')")
        await db.execute("""CREATE TABLE IF NOT EXISTS automations (
            id INTEGER PRIMARY KEY AUTOINCREMENT, 
            uid INTEGER, 
            trigger TEXT, 
            action TEXT, 
            params TEXT
        )""")
        await db.commit()

# ... (other meta/state functions remain the same) ...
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

# ... (state functions) ...

# Automation functions
async def add_automation(uid, trigger, action, params={}):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO automations (uid, trigger, action, params) VALUES (?, ?, ?, ?)", (uid, trigger, action, json.dumps(params)))
        await db.commit()

async def get_automations(uid):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT trigger, action, params FROM automations WHERE uid=?", (uid,)) as cur:
            rows = await cur.fetchall()
            result = []
            for r in rows:
                p = json.loads(r[2])
                p['trigger'] = r[0]
                p['action'] = r[1]
                result.append(p)
            return result

async def clear_automations(uid):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM automations WHERE uid=?", (uid,))
        await db.commit()
