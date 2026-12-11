import json
from telethon.tl.types import User

async def generate_ghost_profile(client, me_id):
    me = await client.get_me()
    dialogs = await client.get_dialogs()
    
    stats = {
        "channels": 0, "groups": 0, "bots": 0, "users": 0,
        "saved_contacts": 0, "mutual_contacts": 0
    }
    unsaved_names = []
    
    contacts = await client.get_contacts()
    saved_ids = {c.id for c in contacts}
    stats["saved_contacts"] = len(saved_ids)
    
    for d in dialogs:
        ent = d.entity
        if hasattr(ent, 'broadcast') and ent.broadcast:
            stats["channels"] += 1
        elif hasattr(ent, 'megagroup') and ent.megagroup:
            stats["groups"] += 1
        elif isinstance(ent, User):
            if ent.bot:
                stats["bots"] += 1
            else:
                stats["users"] += 1
                if ent.id not in saved_ids and ent.first_name:
                    unsaved_names.append(f"{ent.first_name} (@{ent.username or 'No User'})")

    report = f"""👻 **پروفایل سایه شما (Ghost Profile)**
    
👤 **نام:** {me.first_name} {me.last_name or ''}
🔗 **یوزرنیم:** @{me.username or 'ندارد'}
🆔 **آیدی عددی:** `{me.id}`
📞 **شماره:** +{me.phone}

📊 **آمار ارتباطات:**
📢 کانال‌ها: {stats['channels']}
👥 گروه‌ها: {stats['groups']}
🤖 ربات‌ها: {stats['bots']}
💬 پی‌وی‌ها: {stats['users']}

👁 **افراد ناشناس در پی‌وی (بدون شماره):**
""" + "\n".join(unsaved_names[:10]) + "\n\n(ربات همه این‌ها را می‌داند...)"
    return report
