import asyncio
import subprocess
from utils.logger import logger

async def run_system_command(cmd, timeout=15):
    """Runs a shell command on the host machine (GitHub Actions/Render/Termux)."""
    try:
        process = await asyncio.create_subprocess_shell(
            cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=timeout)
        
        out = stdout.decode().strip()
        err = stderr.decode().strip()
        
        if err and not out:
            return f"❌ خطا:\n{err[:1000]}"
        return out[:1000] if out else "✅ دستور اجرا شد (بدون خروجی)."
    except asyncio.TimeoutError:
        process.kill()
        return "⏰ زمان اجرای دستور تمام شد."
    except Exception as e:
        return f"❌ خطای سیستم: {e}"
