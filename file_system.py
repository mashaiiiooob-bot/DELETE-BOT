import os
import json
from utils.logger import logger

class FileSystemAgent:
    def __init__(self, root_dir="."):
        self.root_dir = root_dir
        self.allowed_files = [f for f in os.listdir(root_dir) if f.endswith(".py")]
        logger.info(f"FileSystemAgent initialized with {len(self.allowed_files)} files.")

    def read_file(self, filename):
        if filename not in self.allowed_files:
            return None
        with open(os.path.join(self.root_dir, filename), "r", encoding="utf-8") as f:
            return f.read()

    def write_file(self, filename, content):
        if not filename.endswith(".py"):
            return False
        with open(os.path.join(self.root_dir, filename), "w", encoding="utf-8") as f:
            f.write(content)
        return True

    def backup_file(self, filename):
        backup_name = f"{filename}.bak"
        if os.path.exists(os.path.join(self.root_dir, filename)):
            with open(os.path.join(self.root_dir, filename), "r", encoding="utf-8") as src:
                with open(os.path.join(self.root_dir, backup_name), "w", encoding="utf-8") as dst:
                    dst.write(src.read())
            return backup_name
        return None
