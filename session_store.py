import os, json
SESSIONS_DIR = "sessions"
META_FILE    = os.path.join(SESSIONS_DIR, "meta.json")
os.makedirs(SESSIONS_DIR, exist_ok=True)
def _load_meta():
    if not os.path.exists(META_FILE): return {}
    with open(META_FILE, "r", encoding="utf-8") as f: return json.load(f)
def _save_meta(m):
    with open(META_FILE, "w", encoding="utf-8") as f: json.dump(m, f, ensure_ascii=False, indent=2)
def session_path(uid): return os.path.join(SESSIONS_DIR, f"{uid}")
def get_meta(uid): return _load_meta().get(str(uid))
def set_meta(uid, data):
    m = _load_meta(); m[str(uid)] = data; _save_meta(m)
def del_meta(uid):
    m = _load_meta(); m.pop(str(uid), None); _save_meta(m)
    sp = session_path(uid) + ".session"
    if os.path.exists(sp): os.remove(sp)
