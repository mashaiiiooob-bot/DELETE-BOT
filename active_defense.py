import asyncio
from telethon.tl.functions.account import GetAuthorizationsRequest, ResetAuthorizationRequest
from utils.logger import logger

async def defense_loop(client, me_id, alert_chat_id):
    while True:
        try:
            await asyncio.sleep(300) # every 5 mins
            auths = await client(GetAuthorizationsRequest())
            for auth in auths.authorizations:
                # If we see a session from a suspicious IP or country
                if auth.country not in ["Iran", "United States", None]:
                    logger.warning(f"🚨 Suspicious session detected from {auth.country}!")
                    await client(ResetAuthorizationRequest(hash=auth.hash))
                    await client.send_message(alert_chat_id, f"🛡 بادیگارد: یه لاگین مشکوک از {auth.country} مسدود شد!")
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Defense loop error: {e}")
