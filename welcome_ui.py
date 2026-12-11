import time
from datetime import datetime
from telethon import Button

def get_welcome_text(user_name):
    now = datetime.now()
    time_str = now.strftime("%H:%M")
    date_str = now.strftime("%Y/%m/%d")
    
    return f"""
✨ **به دنیای مدیریت هوشمند تلگرام خوش آمدید** ✨

سلام **{user_name}** عزیز 👋
به رباتی وارد شدید که فراتر از یک ابزار ساده است.

🕒 **زمان ورود:** {time_str}
📅 **تاریخ:** {date_str}
⚡️ **وضعیت سیستم:** آنلاین
🛡 **امنیت:** رمزنگاری AES فعال است

برای شروع، یکی از گزینه‌های زیر را انتخاب کنید:
"""

def get_welcome_keyboard():
    return [
        [Button.inline("🚀 شروع سفر", b"tour_start")],
        [
            Button.inline("📊 داشبورد", b"dash_back"),
            Button.inline("⚙️ تنظیمات", b"dash_settings")
        ],
        [Button.inline("ℹ️ درباره ما", b"about_us")]
    ]

def get_tour_step_1():
    text = """
🌟 **قدم اول: اتصال امن**

برای استفاده از تمام قابلیت‌های ربات، باید اکانت تلگرام خود را متصل کنید.
نگران نباشید! تمام اطلاعات شما با رمزنگاری AES-256 محافظت می‌شود.

آماده‌اید؟
"""
    return text, [[Button.inline("🔗 اتصال اکانت", b"login_start")], [Button.inline("🔙 بازگشت", b"tour_back")]]

def get_tour_step_2():
    text = """
⚡️ **قدم دوم: قدرت در دستان شما**

پس از اتصال، شما به قابلیت‌های زیر دسترسی خواهید داشت:
• پاکسازی هوشمند چت‌ها
• تحلیل رفتار و جرم‌شناسی
• داشبورد وب تعاملی
• دستیار هوش مصنوعی

همه چیز آماده است!
"""
    return text, [[Button.inline("🎯 شروع کار", b"dash_back")], [Button.inline("🔙 بازگشت", b"tour_back")]]

def get_about_text():
    return """
💎 **درباره ربات**

این ربات با هدف ارائه‌ی پیشرفته‌ترین تجربه مدیریت تلگرام ساخته شده است.
نسخه: 1.0.0
سازنده: @sunio_team

از همراهی شما سپاسگزاریم.
""", [[Button.inline("🔙 بازگشت", b"tour_back")]]
