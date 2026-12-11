import psutil
import os
import time
from datetime import datetime

START_TIME = time.time()

def get_live_metrics():
    """Returns a snapshot of current system metrics."""
    cpu = psutil.cpu_percent(interval=None)
    ram = psutil.virtual_memory().percent
    disk = psutil.disk_usage("/")
    
    # Collect dependency graph
    graph = {}
    if os.path.exists("dependency_graph.json"):
        import json
        with open("dependency_graph.json", "r") as f:
            graph = json.load(f)
            
    # Uptime
    uptime_seconds = time.time() - START_TIME
    uptime_str = f"{int(uptime_seconds // 3600)}h {int((uptime_seconds % 3600) // 60)}m"
    
    return {
        "cpu": cpu,
        "ram": ram,
        "disk": (disk.used / disk.total) * 100,
        "uptime": uptime_str,
        "graph": graph,
        "timestamp": datetime.now().strftime("%H:%M:%S")
    }
