from telethon import Button
import os

def get_fs_keyboard(path, fs: "VirtualFS"):
    items = fs.ls(path)
    buttons = []
    
    # Up button (if not root)
    if path != "/":
        parent = os.path.dirname(path)
        if parent == "": parent = "/"
        buttons.append([Button.inline("⬆️ بازگشت به بالا", f"fs_nav_{parent}".encode())])
    
    # List dirs first, then files
    dirs = [i for i in items if fs.fs.get(os.path.join(path, i), {}).get("type") == "dir"]
    files = [i for i in items if fs.fs.get(os.path.join(path, i), {}).get("type") == "file"]
    
    for d in dirs:
        new_path = os.path.join(path, d).replace("//", "/")
        buttons.append([Button.inline(f"📁 {d}", f"fs_nav_{new_path}".encode())])
        
    for f in files:
        new_path = os.path.join(path, f).replace("//", "/")
        buttons.append([Button.inline(f"📄 {f}", f"fs_view_{new_path}".encode())])
        
    return buttons

def get_fs_text(path, fs: "VirtualFS"):
    items = fs.ls(path)
    text = f"📂 **مرورگر فایل**\n\n📍 مسیر فعلی: `{path}`\n\n"
    if not items:
        text += "(این پوشه خالی است)"
    else:
        text += f"تعداد آیتم‌ها: {len(items)}"
    return text
