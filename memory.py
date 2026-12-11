import json
import os
from utils.logger import logger

MEMORY_FILE = "agent_memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_memory(data):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

async def remember(uid, key, value):
    mem = load_memory()
    if str(uid) not in mem:
        mem[str(uid)] = {}
    mem[str(uid)][key] = value
    save_memory(mem)
    logger.info(f"Agent remembered: {key} for {uid}")

async def recall(uid, key):
    mem = load_memory()
    return mem.get(str(uid), {}).get(key)
