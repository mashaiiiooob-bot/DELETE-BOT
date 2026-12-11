import os
import secrets
from aiohttp import web
from telethon.tl.types import User

# دیکشنری برای نگه‌داری لینک‌های موقت (uid -> token)
DASHBOARD_TOKENS = {}

async def generate_dashboard_html(client, me_id):
    dialogs = await client.get_dialogs()
    channels = sum(1 for d in dialogs if getattr(d.entity, 'broadcast', False))
    groups = sum(1 for d in dialogs if getattr(d.entity, 'megagroup', False))
    pms = sum(1 for d in dialogs if isinstance(d.entity, User) and not d.entity.bot)
    
    rows = ""
    for d in dialogs[:50]:  # فقط ۵۰ تای اول برای سرعت
        icon = "📢" if getattr(d.entity, 'broadcast', False) else ("👥" if getattr(d.entity, 'megagroup', False) else "💬")
        rows += f"<tr><td>{icon}</td><td>{d.name or 'Unknown'}</td><td>{d.id}</td></tr>"

    html = f"""
    <!DOCTYPE html>
    <html lang="fa" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <title>پنل مدیریت تلگرام</title>
        <style>
            body {{ font-family: Tahoma, sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; padding: 20px; }}
            .container {{ max-width: 800px; margin: auto; background: #1e293b; padding: 20px; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.5); }}
            h1 {{ color: #38bdf8; text-align: center; }}
            .stats {{ display: flex; justify-content: space-around; margin-bottom: 20px; }}
            .stat-box {{ background: #0f172a; padding: 15px; border-radius: 8px; text-align: center; width: 30%; }}
            .stat-box h3 {{ margin: 0; color: #94a3b8; font-size: 14px; }}
            .stat-box p {{ margin: 5px 0 0; font-size: 24px; font-weight: bold; color: #38bdf8; }}
            table {{ width: 100%; border-collapse: collapse; }}
            th, td {{ padding: 12px; text-align: right; border-bottom: 1px solid #334155; }}
            th {{ background: #0f172a; color: #38bdf8; }}
            tr:hover {{ background: #334155; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🌐 پنل مدیریت تلگرام</h1>
            <div class="stats">
                <div class="stat-box"><h3>کانال‌ها</h3><p>{channels}</p></div>
                <div class="stat-box"><h3>گروه‌ها</h3><p>{groups}</p></div>
                <div class="stat-box"><h3>پی‌وی‌ها</h3><p>{pms}</p></div>
            </div>
            <table>
                <tr><th>نوع</th><th>نام چت</th><th>آیدی</th></tr>
                {rows}
            </table>
        </div>
    </body>
    </html>
    """
    return html

async def dashboard_handler(request):
    token = request.match_info.get('token')
    client = DASHBOARD_TOKENS.get(token)
    
    if not client:
        return web.Response(text="لینک منقضی شده است.", status=403)
    
    try:
        html = await generate_dashboard_html(client, request.app['me_id'])
        return web.Response(text=html, content_type='text/html')
    except Exception as e:
        return web.Response(text=f"Error: {e}", status=500)

async def create_dashboard_link(client, me_id):
    token = secrets.token_urlsafe(16)
    DASHBOARD_TOKENS[token] = client
    
    base_url = os.environ.get("WEBHOOK_URL", "http://localhost:8080")
    return f"{base_url}/dash/{token}"
