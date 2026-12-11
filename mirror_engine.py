import re
from collections import Counter
from telethon.tl.types import User, Channel, Chat

async def analyze_mirror(client, me_id):
    dialogs = await client.get_dialogs()
    
    # ۱. دسته‌بندی کانال‌ها و گروه‌ها
    categories = {
        "tech": ["cyber", "crypto", "dev", "code", "hack", "programming", "tech", "cpu", "linux", "software"],
        "news": ["news", "akhbar", "khabar", "press", "media", "update"],
        "entertainment": ["movie", "music", "fun", "joke", "game", "gaming", "meme", "serial"],
        "education": ["learn", "academy", "course", "book", "study", "university", "science"],
        "business": ["market", "trade", "money", "invest", "business", "finance", "shop"]
    }
    
    user_interests = Counter()
    total_dialogs = len(dialogs)
    
    for d in dialogs:
        name = (d.name or "").lower()
        for cat, keywords in categories.items():
            if any(k in name for k in keywords):
                user_interests[cat] += 1

    # پیدا کردن علاقه اصلی
    top_interest = user_interests.most_common(1)[0][0] if user_interests else "نامشخص"
    
    # ۲. تحلیل زمانی (بر اساس زمان آخرین پیام‌ها)
    hours = []
    for d in dialogs[:20]: # فقط ۲۰ چت آخر برای سرعت
        if d.message and hasattr(d.message, 'date'):
            hours.append(d.message.date.hour)
    
    peak_hour = Counter(hours).most_common(1)[0][0] if hours else 12
    time_insight = "شب‌زنده‌گرد 🌙" if (peak_hour > 22 or peak_hour < 4) else ("سحرخیز ☀️" if peak_hour < 10 else "فعال در روز 🌤")

    # ۳. تحلیل شخصیت (بر اساس تعداد گروه و پی‌وی)
    channels = sum(1 for d in dialogs if getattr(d.entity, 'broadcast', False))
    groups = sum(1 for d in dialogs if getattr(d.entity, 'megagroup', False))
    pms = sum(1 for d in dialogs if isinstance(d.entity, User) and not d.entity.bot)
    
    personality = "درون‌گرا (Introvert)" if pms < groups else "برون‌گرا (Extrovert)"

    report = f"""🪞 **تلگرام در آینه (آینه دیجیتال شما)**

🧠 **تحلیل شخصیتی:**
▫️ شخصیت غالب: **{personality}**
▫️ علاقه‌مندی اصلی: **{top_interest.upper()}**
▫️ الگوی فعالیت: **{time_insight}**

📊 **آمار ارتباطات:**
📢 کانال‌ها: {channels}
👥 گروه‌ها: {groups}
💬 پی‌وی‌ها: {pms}

🎯 **این ربات چقدر شما را می‌شناسد:**
شما بیشتر وقت خود را در {top_interest} می‌گذرانید و معمولاً ساعت {peak_hour} فعال هستید.
این نتیجه‌گیری از تحلیل {total_dialogs} چت شما به دست آمده است.

⚠️ *این یک آینه است. هر چه می‌بینید، خودتان هستید.*
    """
    return report
