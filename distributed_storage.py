import asyncio
from utils.logger import logger
from vault import get_or_create_vault

async def store_distributed(client, me_id, file_data, label="file"):
    """Stores sharded file across multiple vault channels."""
    from shard_engine import shard_data
    chunks = shard_data(file_data)
    
    channel = await get_or_create_vault(client, me_id)
    stored = []
    
    for c in chunks:
        msg = await client.send_message(channel, __import__('json').dumps(c))
        stored.append(msg.id)
        
    return {"label": label, "chunks": len(chunks), "stored": stored}

async def load_distributed(client, me_id, chunk_count):
    """Retrieves sharded file from vault channel."""
    import json
    from shard_engine import reassemble_data
    channel = await get_or_create_vault(client, me_id)
    msgs = await client.get_messages(channel, limit=chunk_count)
    
    chunks = []
    for m in msgs:
        try:
            chunks.append(json.loads(m.text))
        except:
            continue
            
    if len(chunks) != chunk_count:
        logger.warning(f"Missing chunks: expected {chunk_count}, got {len(chunks)}")
    
    return reassemble_data(chunks)
