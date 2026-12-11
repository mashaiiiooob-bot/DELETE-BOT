from telethon import Button

def get_settings_keyboard():
    return [
        [Button.inline("🌐 تغییر زبان (FA/EN)", b"set_lang")],
        [Button.inline("🔔 اعلان‌ها (روشن/خاموش)", b"set_notif")],
        [Button.inline("🛡 امنیت (بادیگارد)", b"set_security")],
        [Button.inline("💾 بکاپ‌گیری خودکار", b"set_backup")],
        [Button.inline("🔙 بازگشت به داشبورد", b"dash_back")]
    ]

def get_settings_text(lang="fa", notif=True, security=False):
    return f"""
⚙️ **تنظیمات ربات**

🌐 زبان فعلی: {'فارسی' if lang == 'fa' else 'English'}
🔔 اعلان‌ها: {'روشن ✅' if notif else 'خاموش ❌'}
🛡 بادیگارد: {'فعال ✅' if security else 'غیرفعال ❌'}

برای تغییر هر گزینه، روی دکمه‌های زیر بزنید:
"""
