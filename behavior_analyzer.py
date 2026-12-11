import asyncio
from collections import Counter
from datetime import datetime
from utils.logger import logger

async def analyze_user_behavior(client, me_id):
    """Analyzes how the user interacts with the bot and suggests improvements."""
    dialogs = await client.get_dialogs()
    total_messages = 0
    active_hours = Counter()
    
    for d in dialogs[:5]:
        try:
            msgs = await client.get_messages(d.entity, limit=50)
            for m in msgs:
                if m.sender_id == me_id:
                    total_messages += 1
                    active_hours[m.date.hour] += 1
        except:
            continue
            
    peak_hour = active_hours.most_common(1)[0][0] if active_hours else None
    return {
        "total_messages": total_messages,
        "peak_hour": peak_hour,
        "timestamp": datetime.now().isoformat()
    }
