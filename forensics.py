import asyncio
from collections import Counter
from telethon.tl.types import User

async def forensic_analysis(client, me_id):
    """Analyzes message metadata for patterns."""
    dialogs = await client.get_dialogs()
    pms = [d for d in dialogs if isinstance(d.entity, User) and not d.entity.bot]
    
    active_hours = Counter()
    top_contacts = Counter()
    
    for d in pms[:10]:  # Analyze top 10 PMs
        try:
            messages = await client.get_messages(d.entity, limit=50)
            for m in messages:
                if m.sender_id == me_id:
                    active_hours[m.date.hour] += 1
                elif m.sender_id == d.entity.id:
                    top_contacts[d.name] += 1
        except Exception:
            continue
            
    peak_hours = active_hours.most_common(3)
    top_people = top_contacts.most_common(3)
    
    report = "🔬 **گزارش جرم‌شناسی (Forensics)**\n\n"
    report += "⏰ **ساعات فعالیت شما:**\n"
    for hour, count in peak_hours:
        report += f"• ساعت {hour}:00 — {count} پیام\n"
    
    report += "\n👥 **افرادی که بیشترین پیام را برای شما فرستادند:**\n"
    for name, count in top_people:
        report += f"• {name} — {count} پیام\n"
        
    return report
