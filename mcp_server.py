# mcp_server.py
from fastmcp import FastMCP
import psutil
import platform
import datetime

mcp = FastMCP("System-Monitor")

@mcp.tool()
def get_system_status() -> str:
    """Returns real-time CPU, Memory, and System info."""
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent
    boot_time = datetime.datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S")
    
    return (
        f"🖥️ System Status ({datetime.datetime.now().strftime('%H:%M:%S')}):\n"
        f"- CPU Usage: {cpu}%\n"
        f"- RAM Usage: {ram}%\n"
        f"- OS: {platform.system()} {platform.release()}\n"
        f"- Last Boot: {boot_time}"
    )

if __name__ == "__main__":
    mcp.run()
