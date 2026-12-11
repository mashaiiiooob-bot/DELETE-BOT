import asyncio
from utils.logger import logger
from vault import get_or_create_vault

async def append_to_blockchain(client, me_id, event_type, payload):
    """Appends a block to the user's private ledger channel."""
    from ledger import ledger
    channel = await get_or_create_vault(client, me_id)
    
    block = ledger.create_block(event_type, payload)
    
    # Format as JSON so we can verify later
    block_json = __import__('json').dumps(block, ensure_ascii=False, indent=2)
    
    await client.send_message(channel, block_json)
    logger.info(f"Ledger block #{event_type} saved for {me_id}")

async def verify_user_chain(client, me_id):
    """Reads all messages from vault channel, parses blocks, verifies chain."""
    from ledger import ledger
    channel = await get_or_create_vault(client, me_id)
    
    messages = await client.get_messages(channel, limit=1000)
    
    blocks = []
    for m in reversed(messages):
        if m.text:
            try:
                block = __import__('json').loads(m.text)
                blocks.append(block)
            except:
                continue
                
    return ledger.verify_chain(blocks)
