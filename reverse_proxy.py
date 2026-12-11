from aiohttp import web
import json
from utils.logger import logger

async def api_command(request):
    """Allows external tools to send commands to the bot."""
    try:
        data = await request.json()
        cmd = data.get("command")
        if not cmd:
            return web.json_response({"error": "No command"}, status=400)
        
        logger.info(f"External command received: {cmd}")
        return web.json_response({"status": "received", "command": cmd})
    except Exception as e:
        return web.json_response({"error": str(e)}, status=500)

def register_routes(app):
    app.router.add_post("/api/cmd", api_command)
