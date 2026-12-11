import asyncio
import os
from telethon import TelegramClient, events
from telethon.tl.functions.phone import RequestCallRequest, AcceptCallRequest
from telethon.tl.types import PhoneCallProtocol
from utils.logger import logger

async def initiate_call(client, user_id):
    """Initiates a voice call to a user."""
    try:
        # Request a call
        protocol = PhoneCallProtocol(
            udp_p2p=True,
            udp_reflector=True,
            min_layer=65,
            max_layer=92
        )
        result = await client(RequestCallRequest(
            user_id=user_id,
            g_a_hash=os.urandom(32),
            protocol=protocol
        ))
        logger.info(f"Call initiated to {user_id}: {result}")
        return result
    except Exception as e:
        logger.error(f"Call failed: {e}")
        return None

async def accept_call(client, call_id):
    """Accepts an incoming call."""
    try:
        await client(AcceptCallRequest(
            peer=call_id,
            g_b=os.urandom(32),
            protocol=PhoneCallProtocol(
                udp_p2p=True,
                udp_reflector=True,
                min_layer=65,
                max_layer=92
            )
        ))
        return True
    except Exception as e:
        logger.error(f"Accept failed: {e}")
        return False
