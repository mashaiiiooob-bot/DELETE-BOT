import asyncio
from telethon.tl.functions.account import GetAuthorizationsRequest
from telethon.tl.functions.account import ResetAuthorizationRequest
from utils.logger import logger

async def kill_all_other_sessions(client, current_hash):
    try:
        auths = await client(GetAuthorizationsRequest())
        killed = 0
        for auth in auths.authorizations:
            if auth.hash != current_hash:
                await client(ResetAuthorizationRequest(hash=auth.hash))
                killed += 1
        return killed
    except Exception as e:
        logger.error(f"Session killer failed: {e}")
        return 0

async def list_sessions(client):
    try:
        auths = await client(GetAuthorizationsRequest())
        return [{"device": a.device_model, "ip": a.ip, "location": a.country, "active": a.date_active} for a in auths.authorizations]
    except Exception as e:
        return []
