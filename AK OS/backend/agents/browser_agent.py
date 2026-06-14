from core.logger import log_agent, log_error
from core.audit_logger import audit_logger
from core.security import is_safe

import difflib
import json
import logging
import os
import subprocess
import time
import urllib.parse
import webbrowser

from pathlib import Path
from typing import Dict, Optional


class BrowserAgent:
    """
    AK OS Browser Agent

    Features:
    - Website launching
    - Application launching
    - Folder opening
    - File opening
    - Google search
    - Alias learning
    - App installation
    - App closing
    - Security validation
    - Audit logging
    """

    def __init__(self):
        self.logger = logging.getLogger("AKOS.BrowserAgent")
        self.home = Path.home()
        self.start_time = time.time()
        self.alias_file = self.home / "ak_os_aliases.json"
        self.aliases = self.load_aliases()
        self._start_menu_cache = None
        self.stats = {"launches": 0, "searches": 0, "errors": 0}

        self.common_websites = {
            "yt": "youtube.com",
            "youtube": "youtube.com",
            "gmail": "gmail.com",
            "chatgpt": "chatgpt.com",
            "google": "google.com",
            "github": "github.com",
            "whatsapp": "web.whatsapp.com",
            "linkedin": "linkedin.com",
            "x": "x.com",
            "twitter": "x.com",
        }

        self.special_folders = {
            "downloads": self.home / "Downloads",
            "documents": self.home / "Documents",
            "desktop": self.home / "Desktop",
            "pictures": self.home / "Pictures",
            "videos": self.home / "Videos",
            "music": self.home / "Music",
        }

        self.common_apps = {
            "word": ["winword"],
            "excel": ["excel"],
            "powerpoint": ["powerpnt"],
            "paint": ["mspaint"],
            "calculator": ["calc"],
            "calc": ["calc"],
            "notepad": ["notepad"],
            "cmd": ["cmd"],
            "powershell": ["powershell"],
            "task manager": ["taskmgr"],
            "control panel": ["control"],
            "settings": ["cmd", "/c", "start", "", "ms-settings:"],
            "vscode": ["code"],
            "code": ["code"],
        }

    # =====================================
    # ALIASES
    # =====================================
    def load_aliases(self) -> Dict[str, str]:
        try:
            if self.alias_file.exists():
                with open(self.alias_file, "r", encoding="utf-8") as handle:
                    data = json.load(handle)
                if isinstance(data, dict):
                    return data
        except Exception:
            pass
        return {}

    def save_aliases(self) -> bool:
        try:
            with open(self.alias_file, "w", encoding="utf-8") as handle:
                json.dump(self.aliases, handle, indent=4)
            return True
        except Exception:
            return False

    def learn_alias(self, alias: str, actual: str) -> None:
        self.aliases[str(alias).lower().strip()] = str(actual).lower().strip()
        self.save_aliases()

    # =====================================
    # PROCESS
    # =====================================
    def _start_process(self, args):
        subprocess.Popen([str(arg) for arg in args], shell=False)

    def _open_path(self, path: str) -> bool:
        try:
            target = Path(path)
            if os.name == "nt":
                os.startfile(target)
            else:
                self._start_process(["xdg-open", str(target)])
            return True
        except Exception:
            return False

    # =====================================
    # START MENU
    # =====================================
    def get_start_menu_apps(self) -> Dict[str, str]:
        if self._start_menu_cache is not None:
            return dict(self._start_menu_cache)

        apps = {}
        if os.name != "nt":
            return apps

        locations = [
            Path(os.environ.get("PROGRAMDATA", "")) / r"Microsoft\Windows\Start Menu\Programs",
            Path(os.environ.get("APPDATA", "")) / r"Microsoft\Windows\Start Menu\Programs",
        ]

        for location in locations:
            if location.exists():
                for file in location.rglob("*.lnk"):
                    apps[file.stem.lower()] = str(file)

        self._start_menu_cache = apps
        return apps

    # =====================================
    # APP LAUNCHER
    # =====================================
    def launch_best_match(self, target: str) -> bool:
        target = str(target).lower().strip()
        target = self.aliases.get(target, target)

        if target in self.common_apps:
            self._start_process(self.common_apps[target])
            return True

        apps = self.get_start_menu_apps()
        if target in apps:
            return self._open_path(apps[target])

        matches = difflib.get_close_matches(target, apps.keys(), n=1, cutoff=0.55)
        if matches:
            best = matches[0]
            opened = self._open_path(apps[best])
            if opened:
                self.learn_alias(target, best)
            return opened

        return False

    # =====================================
    # URL
    # =====================================
    def _open_url(self, target: str) -> str:
        url = str(target).strip()
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        webbrowser.open(url)
        return f"Opening {url}"

    # =====================================
    # FOLDERS
    # =====================================
    def open_special_folder(self, name: str) -> bool:
        folder = self.special_folders.get(str(name).lower().strip())
        return bool(folder and folder.exists() and self._open_path(folder))

    # =====================================
    # LAUNCH
    # =====================================
    def launch(self, target: str) -> str:
        target = str(target).strip()
        lower = target.lower()

        if lower in self.common_websites:
            return self._open_url(self.common_websites[lower])

        if self.open_special_folder(lower):
            return f"Opening {target}"

        if Path(target).exists() and self._open_path(target):
            return f"Opening {target}"

        if "." in target:
            return self._open_url(target)

        if self.launch_best_match(target):
            return f"Opening {target}"

        webbrowser.open("https://www.google.com/search?q=" + urllib.parse.quote(target))
        return f"Searching {target}"

    # =====================================
    # CLOSE
    # =====================================
    def close(self, target: str) -> str:
        try:
            if os.name == "nt":
                subprocess.Popen(["taskkill", "/f", "/im", f"{target}.exe"])
            return f"Closed {target}"
        except Exception as e:
            return str(e)

    # =====================================
    # INSTALL
    # =====================================
    def install_app(self, app: str) -> str:
        subprocess.Popen(["winget", "install", app])
        return f"Installing {app}"

    # =====================================
    # MAIN
    # =====================================
    def run(self, task: str) -> str:
        command = str(task or "").strip()
        lower = command.lower()

        if not command:
            return "No browser command provided."

        try:
            if not is_safe(command):
                audit_logger.security({"command": command})
                return "Blocked by AK OS Security"

            audit_logger.write("browser_command", {"command": command})
            log_agent("BrowserAgent", command)

            if lower.startswith(("open ", "launch ", "start ")):
                self.stats["launches"] += 1
                return self.launch(command.split(maxsplit=1)[1])

            if lower.startswith(("close ", "kill ")):
                return self.close(command.split(maxsplit=1)[1])

            if lower.startswith("install "):
                return self.install_app(command[8:])

            if lower.startswith("search "):
                query = command[7:]
                self.stats["searches"] += 1
                webbrowser.open("https://www.google.com/search?q=" + urllib.parse.quote(query))
                return f"Searching {query}"

            return self.launch(command)

        except Exception as e:
            self.stats["errors"] += 1
            log_error(str(e))
            return str(e)

    # =====================================
    # HEALTH
    # =====================================
    def health(self) -> Dict[str, int]:
        return {
            "status": "online",
            "uptime_seconds": round(time.time() - self.start_time, 2),
            "aliases": len(self.aliases),
            "launches": self.stats["launches"],
            "searches": self.stats["searches"],
            "errors": self.stats["errors"],
        }

    # =====================================
    # SHUTDOWN
    # =====================================
    def shutdown(self) -> str:
        self.save_aliases()
        return "BrowserAgent shutdown complete"
