import os
import socket
import subprocess
import time

from core.logger import (
    log_agent,
    log_error
)

from core.audit_logger import (
    audit_logger
)

from core.security import (
    is_safe
)

try:
    import psutil
except Exception:
    psutil = None


class SystemAgent:

    def __init__(self):
        self.is_windows = os.name == "nt"
        self.start_time = time.time()

        self.stats = {
            "commands": 0,
            "errors": 0
        }

    # =====================================
    # INTERNAL
    # =====================================

    def _start_process(self, args):
        subprocess.Popen(
            [str(arg) for arg in args],
            shell=False
        )

    def _psutil_unavailable(self):
        return "System telemetry unavailable: psutil not installed"

    def _track(self, action):
        self.stats["commands"] += 1

        audit_logger.write(
            "system_action",
            {
                "action": action
            }
        )

        log_agent(
            "SystemAgent",
            action
        )

    # =====================================
    # POWER
    # =====================================

    def shutdown(self):
        self._track("shutdown")

        self._start_process(
            [
                "shutdown",
                "/s",
                "/t",
                "0"
            ]
        )

        return "Shutting down"

    def restart(self):
        self._track("restart")

        self._start_process(
            [
                "shutdown",
                "/r",
                "/t",
                "0"
            ]
        )

        return "Restarting"

    def logout(self):
        self._track("logout")

        self._start_process(
            [
                "shutdown",
                "/l"
            ]
        )

        return "Logging out"

    def lock(self):
        self._track("lock")

        self._start_process(
            [
                "rundll32.exe",
                "user32.dll,LockWorkStation"
            ]
        )

        return "Locking computer"

    def sleep(self):
        self._track("sleep")

        self._start_process(
            [
                "rundll32.exe",
                "powrprof.dll,SetSuspendState",
                "0,1,0"
            ]
        )

        return "Sleeping"

    # =====================================
    # AUDIO
    # =====================================

    def volume_up(self):
        self._track("volume_up")
        return "Volume up command received"

    def volume_down(self):
        self._track("volume_down")
        return "Volume down command received"

    def mute(self):
        self._track("mute")
        return "Muted"

    def unmute(self):
        self._track("unmute")
        return "Unmuted"

    # =====================================
    # TELEMETRY
    # =====================================

    def battery(self):
        if psutil is None:
            return self._psutil_unavailable()

        try:
            battery = psutil.sensors_battery()

            if not battery:
                return "Battery unavailable"

            return {
                "percent": battery.percent,
                "plugged": battery.power_plugged
            }

        except Exception as e:
            return str(e)

    def cpu(self):
        if psutil is None:
            return self._psutil_unavailable()

        return {
            "percent": psutil.cpu_percent(interval=1)
        }

    def ram(self):
        if psutil is None:
            return self._psutil_unavailable()

        ram = psutil.virtual_memory()

        return {
            "total_gb": round(ram.total / 1024**3, 2),
            "used_gb": round(ram.used / 1024**3, 2),
            "percent": ram.percent
        }

    def disk(self):
        if psutil is None:
            return self._psutil_unavailable()

        disk = psutil.disk_usage(
            "C:\\" if self.is_windows else "/"
        )

        return {
            "total_gb": round(disk.total / 1024**3, 2),
            "used_gb": round(disk.used / 1024**3, 2),
            "percent": disk.percent
        }

    def ip(self):
        try:
            return socket.gethostbyname(
                socket.gethostname()
            )
        except Exception:
            return "Unknown"

    # =====================================
    # WINDOWS TOOLS
    # =====================================

    def task_manager(self):
        self._track("task_manager")
        self._start_process(["taskmgr"])
        return "Opening Task Manager"

    def settings(self):
        self._track("settings")

        self._start_process(
            [
                "cmd",
                "/c",
                "start",
                "",
                "ms-settings:"
            ]
        )

        return "Opening Settings"

    def control_panel(self):
        self._track("control_panel")
        self._start_process(["control"])
        return "Opening Control Panel"

    def device_manager(self):
        self._track("device_manager")
        self._start_process(["devmgmt.msc"])
        return "Opening Device Manager"

    def services(self):
        self._track("services")
        self._start_process(["services.msc"])
        return "Opening Services"

    def registry(self):
        self._track("registry")
        self._start_process(["regedit"])
        return "Opening Registry Editor"

    def cmd(self):
        self._track("cmd")
        self._start_process(["cmd"])
        return "Opening CMD"

    def powershell(self):
        self._track("powershell")
        self._start_process(["powershell"])
        return "Opening PowerShell"

    def terminal(self):
        self._track("terminal")
        self._start_process(["wt"])
        return "Opening Windows Terminal"

    # =====================================
    # HEALTH
    # =====================================

    def health(self):
        return {
            "status": "online",
            "platform": (
                "windows"
                if self.is_windows
                else os.name
            ),
            "psutil": psutil is not None,
            "ip": self.ip(),
            "uptime_seconds": round(
                time.time() - self.start_time,
                2
            ),
            "commands": self.stats["commands"],
            "errors": self.stats["errors"]
        }

    # =====================================
    # SHUTDOWN
    # =====================================

    def service_shutdown(self):
        return "SystemAgent service stopped"


try:
    from core.lazy import LazyProxy

    system = LazyProxy(
        SystemAgent
    )

except Exception:
    system = SystemAgent()


if __name__ == "__main__":
    sys_agent = SystemAgent()

    print(sys_agent.cpu())
    print(sys_agent.ram())
    print(sys_agent.disk())
    print(sys_agent.battery())
    print(sys_agent.ip())