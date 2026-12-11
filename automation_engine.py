import re
import asyncio
from datetime import datetime
from utils.logger import logger

async def process_automation(client, event, me_id):
    """Executes user-defined rules on incoming messages."""
    if not event.message or not event.text: return
    
    # Fetch rules from DB (we'll store them in db.py)
    rules = await __import__('db').get_automations(me_id)
    for rule in rules:
        trigger = rule.get('trigger')
        action = rule.get('action')
        
        if trigger == 'time':
            start_h = rule.get('start_h', 0)
            end_h = rule.get('end_h', 8)
            now_h = datetime.now().hour
            if start_h <= now_h <= end_h:
                await execute_action(client, event, action)
                
        elif trigger == 'keyword':
            keyword = rule.get('keyword', '')
            if keyword.lower() in event.text.lower():
                await execute_action(client, event, action)
                
        elif trigger == 'sender':
            target_id = rule.get('target_id')
            if event.sender_id == target_id:
                await execute_action(client, event, action)

async def execute_action(client, event, action):
    try:
        if action == 'react':
            await event.reply("😴") # Placeholder reaction
        elif action == 'delete':
            await event.delete()
        elif action == 'forward':
            me = await client.get_me()
            await client.send_message(me.id, f"⚠️ پیام از {event.sender_id}:\n{event.text}")
        elif action == 'auto_reply':
            await event.reply("من الان در دسترس نیستم. بعداً جواب می‌دم.")
    except Exception as e:
        logger.error(f"Automation failed: {e}")
