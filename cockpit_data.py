import asyncio
from collections import Counter
from telethon.tl.types import User
from utils.logger import logger

async def get_cockpit_data(client, me_id):
    """Fetches raw data for the cockpit dashboard."""
    dialogs = await client.get_dialogs()
    
    hour_activity = Counter()
    day_activity = Counter()
    
    # فقط ۱۰ چت آخر برای سرعت
    for d in dialogs[:10]:
        try:
            msgs = await client.get_messages(d.entity, limit=30)
            for m in msgs:
                if m.sender_id == me_id and hasattr(m, 'date'):
                    hour_activity[m.date.hour] += 1
                    day_activity[m.date.strftime('%A')] += 1
        except:
            continue
            
    return {"hours": hour_activity, "days": day_activity}

def build_bar_chart(data, max_val=None):
    """Builds an emoji-based bar chart."""
    if not data: return "داده‌ای یافت نشد."
    
    if max_val is None:
        max_val = max(data.values()) if data.values() else 1
        
    chart = ""
    for hour in range(24):
        val = data.get(hour, 0)
        if val == 0: continue
        bar_len = int((val / max_val) * 10)
        chart += f"• ساعت {hour:02d}: {'🟦' * bar_len} ({val})\n"
    return chart

def build_heatmap(data):
    """Builds a textual heatmap for days."""
    days_fa = {"Saturday": "شنبه", "Sunday": "یکشنبه", "Monday": "دوشنبه", "Tuesday": "سه‌شنبه", "Wednesday": "چهارشنبه", "Thursday": "پنجشنبه", "Friday": "جمعه"}
    if not data: return "داده‌ای یافت نشد."
    
    max_val = max(data.values()) if data.values() else 1
    heatmap = ""
    for d_en, d_fa in days_fa.items():
        val = data.get(d_en, 0)
        intensity = "🟩" if val > max_val * 0.7 else ("🟨" if val > max_val * 0.3 else "⬛")
        heatmap += f"{intensity} {d_fa}: {val} پیام\n"
    return heatmap
