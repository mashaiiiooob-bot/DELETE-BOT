import re
from telethon.tl.types import Channel, Chat, User

async def analyze_and_wipe(client, me_id, progress=None):
    dialogs = await client.get_dialogs()
    
    # الگوهای شناسایی اسپم و چت‌های بی‌ارزش
    spam_patterns = [
        r"giveaway", r"airdrop", r"free", r"crypto", r"bot", 
        r"اسپم", r"جوایز", r"هدیه", r"شارژ", r"فالوور",
        r"config", r"proxy", r"vpn"
    ]
    
    to_delete = []
    to_keep = []
    
    for d in dialogs:
        name = (d.name or "").lower()
        # فیلتر کردن کانال‌هایی که اسپم هستن
        is_spam = any(re.search(pat, name) for pat in spam_patterns)
        
        # اگر کانال یا گروه بود و کلمه کلیدی داشت
        if is_spam:
            to_delete.append(d)
        else:
            to_keep.append(d)

    return to_delete, to_keep
