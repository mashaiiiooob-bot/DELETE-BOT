import asyncio
from telethon.tl.types import User

async def send_invisible_message(client, target_username, text, delay=5):
    """Sends a message to a target and deletes it after 'delay' seconds."""
    try:
        # Find the user
        target = await client.get_entity(target_username)
        # Send the message
        msg = await client.send_message(target, text)
        # Wait and delete
        await asyncio.sleep(delay)
        await msg.delete()
        return True
    except Exception as e:
        return False
