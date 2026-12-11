from telethon import Button
from datetime import datetime

def get_dashboard_keyboard(is_logged_in, username=""):
    if not is_logged_in:
        return [
            [Button.inline("🔐 ورود به اکانت", b"login_start")],
            [Button.inline("ℹ️ درباره ربات", b"about")]
        ]
    
    # منوی اصلی برای کاربر لاگین شده
    return [
        [Button.inline("📊 وضعیت اکانت", b"dash_stats"), Button.inline("📋 چت‌ها", b"dash_chats")],
        [Button.inline("🧹 پاکسازی هوشمند", b"dash_wipe"), Button.inline("⚙️ تنظیمات", b"dash_settings")],
        [Button.inline("🧠 هوش مصنوعی", b"dash_ai"), Button.inline("🔬 تحلیل رفتار", b"dash_analyze")],
        [Button.inline("🚪 خروج", b"dash_logout")]
    ]

def get_dashboard_text(is_logged_in, username="", stats=None):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    if not is_logged_in:
        return f"""
👋 **به ربات مدیریت تلگرام خوش آمدید!**

لطفاً برای شروع، اکانت خود را متصل کنید.

⏰ زمان: {now}
"""
    
    return f"""
✨ **داشبورد مدیریت تلگرام** ✨

👤 **کاربر:** @{username or 'ناشناس'}
🟢 **وضعیت:** متصل
⏰ **زمان:** {now}

📊 **آمار سریع:**
• چت‌های فعال: {stats.get('chats', 0) if stats else 0}
• پیام‌های امروز: {stats.get('messages', 0) if stats else 0}

برای ادامه یکی از گزینه‌های زیر را انتخاب کنید:
"""
