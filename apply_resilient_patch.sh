#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

echo "[*] Updating session_store.py for state persistence..."
cat > session_store.py <<'PY'
import os, json

SESSIONS_DIR = "sessions"
META_FILE = os.path.join(SESSIONS_DIR, "meta.json")
STATE_FILE = os.path.join(SESSIONS_DIR, "state.json")

os.makedirs(SESSIONS_DIR, exist_ok=True)

def _load_json(path, default):
    if not os.path.exists(path): return default
    try:
        with open(path, "r", encoding="utf-8") as f: return json.load(f)
    except: return default

def _save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def session_path(uid): return os.path.join(SESSIONS_DIR, f"{uid}")

def get_meta(uid): return _load_json(META_FILE, {}).get(str(uid))

def set_meta(uid, data):
    m = _load_json(META_FILE, {})
    m[str(uid)] = data
    _save_json(META_FILE, m)

def del_meta(uid):
    m = _load_json(META_FILE, {})
    m.pop(str(uid), None)
    _save_json(META_FILE, m)
    sp = session_path(uid) + ".session"
    if os.path.exists(sp): os.remove(sp)

# --- State persistence for GitHub Actions ---
def get_state(uid):
    states = _load_json(STATE_FILE, {})
    return states.get(str(uid))

def set_state(uid, phone, stage):
    states = _load_json(STATE_FILE, {})
    states[str(uid)] = {"phone": phone, "stage": stage}
    _save_json(STATE_FILE, states)

def del_state(uid):
    states = _load_json(STATE_FILE, {})
    states.pop(str(uid), None)
    _save_json(STATE_FILE, states)
PY

echo "[*] Updating auth.py for resilient login..."
cat > auth.py <<'PY'
import asyncio
from telethon import TelegramClient
from telethon.errors import (
    SessionPasswordNeededError, PhoneCodeInvalidError,
    PhoneCodeExpiredError, FloodWaitError
)
import config
import session_store as store

async def begin(uid, phone):
    sp = store.session_path(uid)
    client = TelegramClient(sp, config.API_ID, config.API_HASH)
    await client.connect()

    if await client.is_user_authorized():
        me = await client.get_me()
        store.set_meta(uid, {"id": me.id, "phone": phone, "username": me.username, "name": me.first_name})
        store.del_state(uid)
        return {"ok": True, "already": True, "me": me}

    try:
        await client.send_code_request(phone)
    except FloodWaitError as e:
        await client.disconnect()
        return {"ok": False, "error": f"floodwait {e.seconds}s"}

    store.set_state(uid, phone, "code")
    await client.disconnect()
    return {"ok": True, "already": False}

async def submit_code(uid, code):
    st = store.get_state(uid)
    if not st or st["stage"] != "code": return {"ok": False, "error": "no pending login"}

    sp = store.session_path(uid)
    client = TelegramClient(sp, config.API_ID, config.API_HASH)
    await client.connect()

    try:
        await client.sign_in(st["phone"], code)
    except SessionPasswordNeededError:
        store.set_state(uid, st["phone"], "password")
        await client.disconnect()
        return {"ok": True, "need_password": True}
    except PhoneCodeInvalidError:
        await client.disconnect()
        return {"ok": False, "error": "invalid code"}
    except PhoneCodeExpiredError:
        store.del_state(uid)
        await client.disconnect()
        return {"ok": False, "error": "code expired, /login again"}
    except FloodWaitError as e:
        await client.disconnect()
        return {"ok": False, "error": f"floodwait {e.seconds}s"}

    me = await client.get_me()
    store.set_meta(uid, {"id": me.id, "phone": st["phone"], "username": me.username, "name": me.first_name})
    store.del_state(uid)
    await client.disconnect()
    return {"ok": True, "done": True, "me": me}

async def submit_password(uid, password):
    st = store.get_state(uid)
    if not st or st["stage"] != "password": return {"ok": False, "error": "no password prompt"}

    sp = store.session_path(uid)
    client = TelegramClient(sp, config.API_ID, config.API_HASH)
    await client.connect()

    try:
        await client.sign_in(password=password)
    except Exception as e:
        await client.disconnect()
        return {"ok": False, "error": str(e)}

    me = await client.get_me()
    store.set_meta(uid, {"id": me.id, "phone": st["phone"], "username": me.username, "name": me.first_name})
    store.del_state(uid)
    await client.disconnect()
    return {"ok": True, "done": True, "me": me}

async def get_client(uid):
    meta = store.get_meta(uid)
    if not meta: return None
    sp = store.session_path(uid)
    client = TelegramClient(sp, config.API_ID, config.API_HASH)
    await client.connect()
    if await client.is_user_authorized():
        return client
    return None

async def logout(uid):
    c = await get_client(uid)
    if c:
        try: await c.log_out()
        except: pass
        await c.disconnect()
    store.del_meta(uid)
    store.del_state(uid)
PY

echo "[*] Updating .github/workflows/bot.yml..."
mkdir -p .github/workflows
cat > .github/workflows/bot.yml <<'YML'
name: tg-wipe-bot

on:
  workflow_dispatch:
  schedule:
    - cron: "0 */5 * * *"
  push:
    branches: [main]

concurrency:
  group: tg-wipe-bot
  cancel-in-progress: false

permissions:
  actions: write
  contents: read

jobs:
  run:
    runs-on: ubuntu-latest
    timeout-minutes: 330

    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.11" }

      - name: restore sessions
        uses: actions/cache@v4
        with:
          path: sessions
          key: sessions-${{ github.run_id }}
          restore-keys: sessions-

      - name: install deps
        run: pip install -r requirements.txt

      - name: write config
        run: |
          cat > config.py <<'PY'
          import os
          def _get(k, d=""):
              return os.environ.get(k, d)
          API_ID    = int(_get("API_ID", "0"))
          API_HASH  = _get("API_HASH", "")
          BOT_TOKEN = _get("BOT_TOKEN", "")
          CONCURRENCY = int(_get("CONCURRENCY", "4"))
          BASE_DELAY  = float(_get("BASE_DELAY", "0.1"))
          BLOCK_BOTS  = _get("BLOCK_BOTS", "true").lower() == "true"
          MAX_RETRIES = int(_get("MAX_RETRIES", "6"))
          PY

      - name: run bot
        env:
          API_ID: ${{ secrets.API_ID }}
          API_HASH: ${{ secrets.API_HASH }}
          BOT_TOKEN: ${{ secrets.BOT_TOKEN }}
        run: timeout 19800 python bot.py || true

      - name: save sessions
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: sessions-${{ github.run_id }}
          path: sessions
          if-no-files-found: ignore
          retention-days: 7

      - name: self-restart
        if: always()
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          curl -s -X POST \
            -H "Authorization: Bearer $GH_TOKEN" \
            -H "Accept: application/vnd.github+json" \
            "https://api.github.com/repos/${{ github.repository }}/actions/workflows/bot.yml/dispatches" \
            -d '{"ref":"main"}'
YML

echo "[+] Patch applied successfully."
