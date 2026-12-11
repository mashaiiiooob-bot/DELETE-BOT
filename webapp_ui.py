import os
from aiohttp import web
from datetime import datetime

async def premium_dashboard_handler(request):
    token = request.match_info.get('token')
    # Verify token (for simplicity, we check against a global set)
    from web_dashboard import DASHBOARD_TOKENS
    client = DASHBOARD_TOKENS.get(token)
    if not client:
        return web.Response(text="لینک منقضی شده است.", status=403)

    try:
        me = await client.get_me()
        dialogs = await client.get_dialogs()
        
        channels = sum(1 for d in dialogs if getattr(d.entity, 'broadcast', False))
        groups = sum(1 for d in dialogs if getattr(d.entity, 'megagroup', False))
        pms = sum(1 for d in dialogs if isinstance(d.entity, __import__('telethon').tl.types.User) and not d.entity.bot)
        
        # Generate rows
        rows = ""
        for d in dialogs[:30]:
            icon = "📢" if getattr(d.entity, 'broadcast', False) else ("👥" if getattr(d.entity, 'megagroup', False) else "💬")
            rows += f"<tr><td>{icon}</td><td>{d.name or 'ناشناس'}</td><td><span class='badge'>فعال</span></td></tr>"

        html = f"""
        <!DOCTYPE html>
        <html lang="fa" dir="rtl">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>داشبورد مدیریت</title>
            <script src="https://telegram.org/js/telegram-web-app.js"></script>
            <style>
                @import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;700&display=swap');
                body {{
                    font-family: 'Vazirmatn', sans-serif;
                    background: linear-gradient(135deg, #0f172a, #1e293b);
                    color: #f8fafc;
                    margin: 0;
                    padding: 20px;
                    min-height: 100vh;
                }}
                .container {{
                    max-width: 800px;
                    margin: 0 auto;
                    background: rgba(30, 41, 59, 0.7);
                    backdrop-filter: blur(10px);
                    border: 1px solid rgba(255,255,255,0.1);
                    border-radius: 16px;
                    padding: 24px;
                    box-shadow: 0 8px 32px rgba(0,0,0,0.3);
                }}
                h1 {{ text-align: center; color: #38bdf8; margin-bottom: 24px; }}
                .stats-grid {{
                    display: grid;
                    grid-template-columns: repeat(3, 1fr);
                    gap: 16px;
                    margin-bottom: 24px;
                }}
                .stat-card {{
                    background: rgba(15, 23, 42, 0.6);
                    padding: 16px;
                    border-radius: 12px;
                    text-align: center;
                    border: 1px solid rgba(56, 189, 248, 0.2);
                }}
                .stat-card h3 {{ margin: 0; color: #94a3b8; font-size: 14px; }}
                .stat-card p {{ margin: 8px 0 0; font-size: 28px; font-weight: bold; color: #38bdf8; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 16px; }}
                th, td {{ padding: 12px; text-align: right; border-bottom: 1px solid rgba(255,255,255,0.05); }}
                th {{ color: #38bdf8; font-weight: normal; }}
                tr:hover {{ background: rgba(56, 189, 248, 0.05); }}
                .badge {{
                    background: #22c55e; color: #fff; padding: 4px 8px; border-radius: 6px; font-size: 12px;
                }}
                .btn {{
                    display: block; width: 100%; padding: 14px; margin-top: 20px;
                    background: #38bdf8; color: #0f172a; border: none; border-radius: 8px;
                    font-weight: bold; font-size: 16px; cursor: pointer; transition: 0.3s;
                }}
                .btn:hover {{ background: #7dd3fc; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>👋 خوش آمدید، {me.first_name}</h1>
                <div class="stats-grid">
                    <div class="stat-card"><h3>کانال‌ها</h3><p>{channels}</p></div>
                    <div class="stat-card"><h3>گروه‌ها</h3><p>{groups}</p></div>
                    <div class="stat-card"><h3>پی‌وی‌ها</h3><p>{pms}</p></div>
                </div>
                <table>
                    <tr><th>نوع</th><th>نام</th><th>وضعیت</th></tr>
                    {rows}
                </table>
                <button class="btn" onclick="Telegram.WebApp.sendData('wipe_request')">🚀 شروع پاکسازی</button>
            </div>
        </body>
        </html>
        """
        return web.Response(text=html, content_type='text/html')
    except Exception as e:
        return web.Response(text=f"Error: {e}", status=500)
