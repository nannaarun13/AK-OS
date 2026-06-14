import subprocess
from typing import List


class InstallerAgent:

    def __init__(self):
        self.executable = "winget"

    def _run_winget_capture(self, args: List[str]) -> str:
        result = subprocess.run(
            [self.executable, *args],
            capture_output=True,
            text=True,
            timeout=60,
            shell=False
        )

        output = result.stdout.strip() or result.stderr.strip()
        if result.returncode != 0:
            return output or f"Winget exited with code {result.returncode}"
        return output

    def _start_winget(self, args: List[str]) -> None:
        subprocess.Popen(
            [self.executable, *args],
            shell=False
        )

    def search(self, app):

        try:

            return self._run_winget_capture(["search", app])

        except Exception as e:

            return str(e)

    def install(self, app):

        try:

            self._start_winget(["install", app])

            return f"Installing {app}"

        except Exception as e:

            return str(e)

    def uninstall(self, app):

        try:

            self._start_winget(["uninstall", app])

            return f"Uninstalling {app}"

        except Exception as e:

            return str(e)

    def update(self):

        try:

            self._start_winget(["upgrade", "--all"])

            return "Updating applications"

        except Exception as e:

            return str(e)


if __name__ == "__main__":
    inst = InstallerAgent()
    print(inst.search("google chrome"))

# Expose a lazy proxy for import-time use in the application
try:
    from core.lazy import LazyProxy
    installer = LazyProxy(InstallerAgent)
except Exception:
    installer = InstallerAgent()
