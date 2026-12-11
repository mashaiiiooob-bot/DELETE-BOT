import os

async def save_incoming_file(event, save_dir="downloads"):
    """Saves a document sent to the bot to the local disk."""
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)
        
    if not event.message.file:
        return None
        
    filename = event.message.file.name or "unknown_file"
    path = os.path.join(save_dir, filename)
    
    await event.message.download_media(file=path)
    return path
