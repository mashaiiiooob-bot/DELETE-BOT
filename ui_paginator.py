from telethon import Button

def paginate_list(items, page=0, per_page=5, callback_prefix=""):
    """Creates a paginated list of buttons."""
    start = page * per_page
    end = start + per_page
    current_items = items[start:end]
    
    buttons = []
    for item in current_items:
        buttons.append([Button.inline(item["name"][:30], f"{callback_prefix}{item['id']}".encode())])
    
    nav = []
    if page > 0:
        nav.append(Button.inline("⬅️ قبلی", f"{callback_prefix}page_{page-1}".encode()))
    if end < len(items):
        nav.append(Button.inline("بعدی ➡️", f"{callback_prefix}page_{page+1}".encode()))
    
    if nav:
        buttons.append(nav)
        
    buttons.append([Button.inline("🔙 بازگشت به داشبورد", b"dash_back")])
    return buttons
