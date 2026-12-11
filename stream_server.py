import os
import aiohttp
from aiohttp import web
from utils.logger import logger

async def stream_file_handler(request):
    """Serves a file with range support for media streaming."""
    token = request.match_info.get('token')
    file_path = request.app['stream_files'].get(token)
    
    if not file_path or not os.path.exists(file_path):
        return web.Response(text="File not found.", status=404)
        
    # Simple range support
    file_size = os.path.getsize(file_path)
    range_header = request.headers.get('Range', None)
    
    if range_header:
        start, end = range_header.replace('bytes=', '').split('-')
        start = int(start)
        end = int(end) if end else file_size - 1
        length = end - start + 1
        
        with open(file_path, 'rb') as f:
            f.seek(start)
            data = f.read(length)
            
        return web.Response(
            body=data,
            status=206,
            headers={
                'Content-Range': f'bytes {start}-{end}/{file_size}',
                'Accept-Ranges': 'bytes',
                'Content-Type': 'audio/mpeg'
            }
        )
    else:
        return web.FileResponse(file_path)

async def stream_page_handler(request):
    """Serves a beautiful HTML player."""
    token = request.match_info.get('token')
    file_path = request.app['stream_files'].get(token)
    
    if not file_path or not os.path.exists(file_path):
        return web.Response(text="File not found.", status=404)
        
    html = f"""
    <!DOCTYPE html>
    <html lang="fa" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>پخش زنده</title>
        <style>
            body {{
                background: linear-gradient(135deg, #0f172a, #1e293b);
                color: #fff;
                font-family: 'Vazirmatn', sans-serif;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                height: 100vh;
                margin: 0;
            }}
            .player {{
                background: rgba(30, 41, 59, 0.7);
                backdrop-filter: blur(10px);
                padding: 24px;
                border-radius: 16px;
                text-align: center;
                box-shadow: 0 8px 32px rgba(0,0,0,0.3);
            }}
            audio {{ width: 100%; margin-top: 16px; }}
            h1 {{ color: #38bdf8; }}
        </style>
    </head>
    <body>
        <div class="player">
            <h1>🎵 پخش زنده رادیو</h1>
            <p>در حال پخش: {os.path.basename(file_path)}</p>
            <audio controls autoplay>
                <source src="/stream/{token}" type="audio/mpeg">
                مرورگر شما از پخش صدا پشتیبانی نمی‌کند.
            </audio>
        </div>
    </body>
    </html>
    """
    return web.Response(text=html, content_type='text/html')

def register_stream_routes(app):
    app['stream_files'] = {}
    app.router.add_get("/stream/{token}", stream_file_handler)
    app.router.add_get("/radio/{token}", stream_page_handler)

async def create_stream_token(app, file_path):
    import secrets
    token = secrets.token_urlsafe(16)
    app['stream_files'][token] = file_path
    return token
