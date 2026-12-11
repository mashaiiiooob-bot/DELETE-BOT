import json
import os
from utils.logger import logger

FS_FILE = "virtual_fs.json"

class VirtualFS:
    def __init__(self):
        self.fs = self._load()

    def _load(self):
        if os.path.exists(FS_FILE):
            with open(FS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        # Default structure
        return {
            "/": {"type": "dir", "children": ["Documents", "Media", "System"]},
            "/Documents": {"type": "dir", "children": ["notes.txt"]},
            "/Documents/notes.txt": {"type": "file", "content": "سلام! این یک فایل متنی است."},
            "/Media": {"type": "dir", "children": []},
            "/System": {"type": "dir", "children": ["config.json"]},
            "/System/config.json": {"type": "file", "content": "{\"theme\": \"dark\"}"}
        }

    def _save(self):
        with open(FS_FILE, "w", encoding="utf-8") as f:
            json.dump(self.fs, f, ensure_ascii=False, indent=2)

    def ls(self, path):
        if path in self.fs and self.fs[path]["type"] == "dir":
            return self.fs[path]["children"]
        return []

    def read(self, path):
        if path in self.fs and self.fs[path]["type"] == "file":
            return self.fs[path]["content"]
        return None

    def write(self, path, content):
        if path in self.fs and self.fs[path]["type"] == "file":
            self.fs[path]["content"] = content
            self._save()
            return True
        return False

    def mkdir(self, path):
        parent = os.path.dirname(path)
        name = os.path.basename(path)
        if parent in self.fs and self.fs[parent]["type"] == "dir":
            if name not in self.fs[parent]["children"]:
                self.fs[parent]["children"].append(name)
                self.fs[path] = {"type": "dir", "children": []}
                self._save()
                return True
        return False

    def touch(self, path):
        parent = os.path.dirname(path)
        name = os.path.basename(path)
        if parent in self.fs and self.fs[parent]["type"] == "dir":
            if name not in self.fs[parent]["children"]:
                self.fs[parent]["children"].append(name)
                self.fs[path] = {"type": "file", "content": ""}
                self._save()
                return True
        return False

    def rm(self, path):
        parent = os.path.dirname(path)
        name = os.path.basename(path)
        if parent in self.fs and name in self.fs[parent]["children"]:
            self.fs[parent]["children"].remove(name)
            if path in self.fs:
                del self.fs[path]
            self._save()
            return True
        return False
