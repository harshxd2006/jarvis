"""
JARVIS System Monitor - Real-time PC stats
"""
import psutil
import platform
import socket
import time
import json
from datetime import datetime
import subprocess
import os


class SystemMonitor:
    def __init__(self):
        self.start_time = time.time()

    def get_full_stats(self) -> dict:
        """Get comprehensive system statistics"""
        return {
            "cpu": self.get_cpu_info(),
            "memory": self.get_memory_info(),
            "disk": self.get_disk_info(),
            "network": self.get_network_info(),
            "battery": self.get_battery_info(),
            "system": self.get_system_info(),
            "processes": self.get_top_processes(),
            "uptime": self.get_uptime(),
            "temperature": self.get_temperature()
        }

    def get_cpu_info(self) -> dict:
        return {
            "percent": psutil.cpu_percent(interval=0.5),
            "cores": psutil.cpu_count(logical=False),
            "threads": psutil.cpu_count(logical=True),
            "freq_current": round(psutil.cpu_freq().current, 2) if psutil.cpu_freq() else 0,
            "freq_max": round(psutil.cpu_freq().max, 2) if psutil.cpu_freq() else 0,
            "per_core": psutil.cpu_percent(percpu=True)
        }

    def get_memory_info(self) -> dict:
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        return {
            "total": round(mem.total / (1024**3), 2),
            "used": round(mem.used / (1024**3), 2),
            "available": round(mem.available / (1024**3), 2),
            "percent": mem.percent,
            "swap_total": round(swap.total / (1024**3), 2),
            "swap_used": round(swap.used / (1024**3), 2),
            "swap_percent": swap.percent
        }

    def get_disk_info(self) -> list:
        disks = []
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                disks.append({
                    "device": partition.device,
                    "mountpoint": partition.mountpoint,
                    "fstype": partition.fstype,
                    "total": round(usage.total / (1024**3), 2),
                    "used": round(usage.used / (1024**3), 2),
                    "free": round(usage.free / (1024**3), 2),
                    "percent": usage.percent
                })
            except PermissionError:
                continue
        return disks

    def get_network_info(self) -> dict:
        net = psutil.net_io_counters()
        connections = psutil.net_connections(kind='inet')
        
        # Get local IP
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
        except Exception:
            local_ip = "N/A"

        return {
            "bytes_sent": round(net.bytes_sent / (1024**2), 2),
            "bytes_recv": round(net.bytes_recv / (1024**2), 2),
            "packets_sent": net.packets_sent,
            "packets_recv": net.packets_recv,
            "local_ip": local_ip,
            "hostname": socket.gethostname(),
            "active_connections": len(connections)
        }

    def get_battery_info(self) -> dict:
        battery = psutil.sensors_battery()
        if battery:
            return {
                "percent": battery.percent,
                "plugged": battery.power_plugged,
                "time_left": str(
                    round(battery.secsleft / 3600, 2)
                ) + " hrs" if battery.secsleft > 0 else "Charging"
            }
        return {"percent": 100, "plugged": True, "time_left": "AC Power"}

    def get_system_info(self) -> dict:
        return {
            "os": platform.system(),
            "os_version": platform.version(),
            "os_release": platform.release(),
            "architecture": platform.architecture()[0],
            "processor": platform.processor(),
            "machine": platform.machine(),
            "hostname": platform.node(),
            "python_version": platform.python_version()
        }

    def get_top_processes(self, limit=10) -> list:
        processes = []
        for proc in psutil.process_iter(
            ['pid', 'name', 'cpu_percent', 'memory_percent', 'status']
        ):
            try:
                info = proc.info
                processes.append(info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        processes.sort(key=lambda x: x.get('cpu_percent', 0) or 0, reverse=True)
        return processes[:limit]

    def get_uptime(self) -> str:
        boot_time = psutil.boot_time()
        uptime_seconds = time.time() - boot_time
        hours = int(uptime_seconds // 3600)
        minutes = int((uptime_seconds % 3600) // 60)
        return f"{hours}h {minutes}m"

    def get_temperature(self) -> dict:
        try:
            temps = psutil.sensors_temperatures()
            if temps:
                return {
                    name: [{"label": t.label, "current": t.current, "high": t.high}
                           for t in entries]
                    for name, entries in temps.items()
                }
        except Exception:
            pass
        return {"status": "Not available on this system"}

    def kill_process(self, pid: int) -> bool:
        """Kill a process by PID"""
        try:
            proc = psutil.Process(pid)
            proc.terminate()
            return True
        except Exception:
            return False

    def kill_process_by_name(self, name: str) -> int:
        """Kill all processes matching name"""
        killed = 0
        for proc in psutil.process_iter(['name']):
            try:
                if name.lower() in proc.info['name'].lower():
                    proc.terminate()
                    killed += 1
            except Exception:
                continue
        return killed