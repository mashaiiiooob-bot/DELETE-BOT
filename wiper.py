import asyncio
from telethon import TelegramClient
from telethon.errors import FloodWaitError, SessionPasswordNeededError
from telethon.tl.functions.channels import LeaveChannelRequest
from telethon.tl.functions.contacts import BlockRequest
from telethon.tl.functions.messages import DeleteHistoryRequest
from telethon.tl.types import Channel, Chat, User

SKIP_IDS = {777000}

CONCURRENCY = 4
BASE_DELAY = 0.1
MAX_RETRIES = 6
FLOOD_BASE = 1.5


async def _call(coro_factory, label, sem):
    """Run one Telegram operation with bounded concurrency and FloodWait retries."""
    async with sem:
        for attempt in range(MAX_RETRIES):
            try:
                await coro_factory()
                await asyncio.sleep(BASE_DELAY)
                return True, None
            except FloodWaitError as e:
                wait = e.seconds + 2 + attempt * FLOOD_BASE
                print(f"[flood] {label}: {wait:.1f}s")
                await asyncio.sleep(wait)
            except Exception as e:
                return False, str(e)
        return False, "retries exhausted"


async def inventory(client):
    dialogs = await client.get_dialogs()
    return [{
        "kind": type(d.entity).__name__,
        "id": d.id,
        "name": d.name or "(no name)",
        "is_bot": isinstance(d.entity, User) and getattr(d.entity, "bot", False),
    } for d in dialogs]


async def wipe(client, me_id, progress=None, block_bots=True):
    dialogs = await client.get_dialogs()
    targets = [d for d in dialogs if d.id not in SKIP_IDS and d.id != me_id]

    sem = asyncio.Semaphore(CONCURRENCY)
    stats = {
        "ok": 0,
        "fail": 0,
        "skip": len(dialogs) - len(targets),
        "blocked": 0,
    }
    done = 0
    lock = asyncio.Lock()

    async def handle(d):
        nonlocal done
        ent = d.entity
        name = d.name or "(no name)"

        if isinstance(ent, Channel):
            ok, err = await _call(
                lambda: client(LeaveChannelRequest(ent)),
                f"leave:{name}",
                sem,
            )
            action = "left"
        elif isinstance(ent, Chat):
            ok, err = await _call(
                lambda: client.delete_dialog(ent),
                f"group:{name}",
                sem,
            )
            action = "deleted group"
        else:
            if block_bots and isinstance(ent, User) and getattr(ent, "bot", False):
                bok, berr = await _call(
                    lambda: client(BlockRequest(id=ent)),
                    f"block:{name}",
                    sem,
                )
                if bok:
                    async with lock:
                        stats["blocked"] += 1
                    print(f"[blocked] {name}")
                else:
                    print(f"[fail] block {name}: {berr}")

            ok, err = await _call(
                lambda: client(DeleteHistoryRequest(
                    peer=ent,
                    max_id=0,
                    just_clear=False,
                    revoke=True,
                )),
                f"delpm:{name}",
                sem,
            )
            action = "deleted pm"

        async with lock:
            done += 1
            if ok:
                stats["ok"] += 1
                print(f"[{action}] {name}")
            else:
                stats["fail"] += 1
                print(f"[fail] {name}: {err}")

            if progress and (done % 5 == 0 or done == len(targets)):
                await progress(done, len(targets), name, dict(stats))

    await asyncio.gather(*(handle(d) for d in targets))
    return stats


async def start_user_client(cfg):
    client = TelegramClient(cfg.SESSION, cfg.API_ID, cfg.API_HASH)
    await client.connect()
    if not await client.is_user_authorized():
        await client.send_code_request(cfg.PHONE)
        code = input("[?] login code: ").strip()
        try:
            await client.sign_in(cfg.PHONE, code)
        except SessionPasswordNeededError:
            await client.sign_in(password=cfg.PASSWORD or input("[?] 2FA: "))
    return client
