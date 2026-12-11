import os
from aiohttp import web
from network_sim import generate_network_html

NETWORK_TOKENS = {}

async def network_handler(request):
    token = request.match_info.get('token')
    client = NETWORK_TOKENS.get(token)
    if not client:
        return web.Response(text="لینک منقضی شده است.", status=403)
    
    try:
        me = await client.get_me()
        html = await generate_network_html(client, me.id, token)
        return web.Response(text=html, content_type='text/html')
    except Exception as e:
        return web.Response(text=f"Error: {e}", status=500)

async def create_network_link(client, me_id):
    import secrets
    token = secrets.token_urlsafe(16)
    NETWORK_TOKENS[token] = client
    base_url = os.environ.get("WEBHOOK_URL", "http://localhost:8080")
    return f"{base_url}/osint/{token}"
