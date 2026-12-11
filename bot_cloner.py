import asyncio
import os
import shutil
import subprocess
import zipfile
from utils.logger import logger

async def clone_bot(new_token, new_name="ClonedBot"):
    """
    Creates a new folder with all bot files, and patches the token.
    This simulates spawning a new instance of the bot.
    """
    clone_dir = f"clones/{new_name}"
    os.makedirs(clone_dir, exist_ok=True)
    
    # List of files to copy
    files = ["bot.py", "auth.py", "wiper.py", "session_store.py", "db.py", "config.py"]
    for f in files:
        if os.path.exists(f):
            shutil.copy2(f, os.path.join(clone_dir, f))
    
    # Copy utils and handlers folders
    for folder in ["utils", "handlers"]:
        if os.path.exists(folder):
            shutil.copytree(folder, os.path.join(clone_dir, folder), dirs_exist_ok=True)
            
    # Patch config.py with new token
    config_path = os.path.join(clone_dir, "config.py")
    if os.path.exists(config_path):
        with open(config_path, "r") as f:
            content = f.read()
        # Replace BOT_TOKEN line
        import re
        content = re.sub(r'BOT_TOKEN\s*=\s*["\'].*?["\']', f'BOT_TOKEN = "{new_token}"', content)
        with open(config_path, "w") as f:
            f.write(content)
            
    # Create a zip for the user
    zip_name = f"{new_name}.zip"
    with zipfile.ZipFile(zip_name, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(clone_dir):
            for file in files:
                zf.write(os.path.join(root, file), os.path.relpath(os.path.join(root, file), clone_dir))
                
    logger.info(f"✅ Bot cloned: {new_name}")
    return zip_name
