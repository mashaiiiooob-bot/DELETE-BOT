import asyncio
import os
from telethon.tl.types import Channel, Chat, User
from graphviz import Digraph
from utils.logger import logger

async def generate_graph(client, me_id):
    logger.info("Generating network graph...")
    dialogs = await client.get_dialogs()
    
    # ساخت گراف
    dot = Digraph(comment='Telegram Network', format='png')
    dot.attr(rankdir='LR', size='10,10')
    
    # گره مرکزی (خود کاربر)
    dot.node('ME', 'You', shape='doublecircle', style='filled', color='gold')
    
    # گروه‌بندی بر اساس نوع
    clusters = {"Channels": [], "Groups": [], "Bots": [], "People": []}
    
    for d in dialogs:
        ent = d.entity
        name = d.name or "Unknown"
        node_id = str(d.id)
        
        if isinstance(ent, Channel):
            clusters["Channels"].append((node_id, name))
            dot.node(node_id, name, shape='box', style='filled', color='lightblue')
        elif isinstance(ent, Chat):
            clusters["Groups"].append((node_id, name))
            dot.node(node_id, name, shape='box', style='filled', color='lightgreen')
        elif isinstance(ent, User):
            if getattr(ent, 'bot', False):
                clusters["Bots"].append((node_id, name))
                dot.node(node_id, name, shape='ellipse', style='filled', color='lightpink')
            else:
                clusters["People"].append((node_id, name))
                dot.node(node_id, name, shape='circle', style='filled', color='lightgray')

        # خطوط ارتباطی
        dot.edge('ME', node_id)

    # خروجی گرفتن
    output_path = f"graph_{me_id}"
    try:
        dot.render(output_path, cleanup=True)
        return f"{output_path}.png"
    except Exception as e:
        logger.error(f"Graphviz error: {e}")
        return None
