import asyncio
import os
import hashlib
from utils.logger import logger
from binary_os import binary_os
from vault import get_or_create_vault

BINARY_STORAGE_FILE = "binary_storage.json"

async def store_binary(client, me_id, file_path):
    """Stores a file in the user's vault channel and records metadata."""
    channel = await get_or_create_vault(client, me_id)
    with open(file_path, "rb") as f:
        data = f.read()
        
    chunks = binary_os.create_executable_chunks(data)
    
    stored = []
    for c in chunks:
        msg = await client.send_message(channel, __import__('json').dumps(c))
        stored.append(msg.id)
        
    metadata = {
        "file": file_path,
        "original_size": len(data),
        "chunks": len(chunks),
        "stored_messages": stored,
        "md5": hashlib.md5(data).hexdigest()
    }
    
    # Save metadata locally
    all_metadata = {}
    if os.path.exists(BINARY_STORAGE_FILE):
        with open(BINARY_STORAGE_FILE, "r") as f:
            all_metadata = __import__('json').load(f)
    all_metadata[file_path] = metadata
    with open(BINARY_STORAGE_FILE, "w") as f:
        __import__('json').dump(all_metadata, f, indent=2)
        
    return metadata

async def load_binary(client, me_id, file_path, output_path="restored_file"):
    """Retrieves a file from Telegram messages and writes it to disk."""
    if not os.path.exists(BINARY_STORAGE_FILE):
        raise FileNotFoundError("No binary storage file found.")
        
    with open(BINARY_STORAGE_FILE, "r") as f:
        metadata = __import__('json').load(f)
        
    if file_path not in metadata:
        raise ValueError(f"File {file_path} not found in storage.")
        
    m = metadata[file_path]
    channel = await get_or_create_vault(client, me_id)
    msgs = await client.get_messages(channel, limit=m["chunks"])
    
    chunks = []
    for msg in msgs:
        try:
            chunks.append(__import__('json').loads(msg.text))
        except:
            continue
            
    data = binary_os.reassemble_executable(chunks)
    
    with open(output_path, "wb") as f:
        f.write(data)
        
    return output_path
