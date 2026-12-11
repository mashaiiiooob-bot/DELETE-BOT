from telethon import Button
from ui_admin import get_admin_keyboard, get_users_list

def get_main_menu():
    return [
        [Button.inline("👤 وضعیت", b"status"), Button.inline("📊 آمار زنده", b"live_stats"), Button.inline("👻 پروفایل سایه", b"ghost_btn"), Button.inline("🪞 آینه دیجیتال", b"mirror_btn"), Button.inline("🌐 پنل وب", b"web_panel"), Button.inline("🕸 گراف شبکه", b"osint_graph")],
        [Button.inline("📋 لیست چت‌ها", b"inventory"), Button.inline("📥 خروجی گرفتن", b"export")],
        [Button.inline("⚠️ پاک‌سازی کل اکانت", b"wipe_menu")],
        [Button.inline("🗄 گاوصندوق", b"vault_btn"), Button.inline("🔬 جرم‌شناسی", b"forensics_btn")],
        [Button.inline("🚪 خروج از اکانت", b"logout"), Button.inline("🚨 قفل اضطراری", b"panic")],
        [Button.inline("🌐 تغییر زبان (FA/EN)", b"toggle_lang")]
    ]

def get_wipe_confirm(code):
    return [
        [Button.inline(f"✅ تایید کد {code}", f"wipe_confirm_{code}".encode())],
        [Button.inline("❌ انصراف", b"cancel")]
    ]

def get_cockpit_menu():
    return [
        [Button.inline("📊 نمودار فعالیت", b"ck_chart"), Button.inline("🔥 نقشه حرارتی", b"ck_heatmap")],
        [Button.inline("🪪 کارت شناسایی", b"ck_idcard"), Button.inline("🔄 بروزرسانی", b"ck_refresh")],
        [Button.inline("🔙 بازگشت", b"dash_back")]
    ]

def get_back_menu():
    return [[Button.inline("🔙 بازگشت", b"back")], [Button.inline("👑 پنل ادمین", b"admin_panel")]]
