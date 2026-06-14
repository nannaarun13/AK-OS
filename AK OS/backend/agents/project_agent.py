import os
import ast
import subprocess
from pathlib import Path

from agents.memory_agent import MemoryAgent

from core.lazy import LazyProxy
from core.logger import (
    log_project,
    log_error
)

from core.audit_logger import (
    audit_logger
)

from core.backup_manager import (
    backup_manager
)


class ProjectAgent:

    def __init__(self):
        self.memory = LazyProxy(
            MemoryAgent
        )

        self.is_windows = (
            os.name == "nt"
        )

    # ==========================================
    # OPEN
    # ==========================================

    def _open_path(self, path):
        try:
            if self.is_windows:
                os.startfile(path)
            else:
                subprocess.Popen(
                    [
                        "xdg-open",
                        str(path)
                    ]
                )

            return True

        except Exception as e:
            log_error(str(e))
            return str(e)

    # ==========================================
    # MEMORY
    # ==========================================

    def save_project(self, name, path):

        audit_logger.write(
            "project_saved",
            {
                "name": name,
                "path": path
            }
        )

        return self.memory.remember(
            f"project_{name}",
            path
        )

    def get_project(self, name):

        return self.memory.recall(
            f"project_{name}"
        )

    # ==========================================
    # OPEN PROJECT
    # ==========================================

    def open_project(self, name):

        path = self.get_project(name)

        if not path:
            return f"Project {name} not found"

        if not os.path.exists(path):
            return f"Path not found: {path}"

        result = self._open_path(path)

        if result is not True:
            return f"Could not open project: {result}"

        audit_logger.write(
            "project_opened",
            {
                "project": name
            }
        )

        return f"Opening {name}"

    # ==========================================
    # VS CODE
    # ==========================================

    def open_vscode(self, name):

        path = self.get_project(name)

        if not path:
            return f"Project {name} not found"

        try:

            subprocess.Popen(
                [
                    "code",
                    path
                ]
            )

            return f"Opening {name} in VS Code"

        except Exception as e:
            return str(e)

    # ==========================================
    # RUN
    # ==========================================

    def run_python(
        self,
        name,
        file_name="run.py"
    ):

        path = self.get_project(name)

        if not path:
            return f"Project {name} not found"

        file_path = os.path.join(
            path,
            file_name
        )

        if not os.path.exists(file_path):
            return f"{file_name} not found"

        subprocess.Popen(
            [
                "python",
                file_path
            ]
        )

        return f"Running {name}"

    # ==========================================
    # SCAN PROJECT
    # ==========================================

    def scan_project(self, path):

        project = Path(path)

        if not project.exists():
            return {
                "status": "error",
                "message": "Project not found"
            }

        py_files = list(
            project.rglob("*.py")
        )

        imports = set()
        syntax_errors = []

        for file in py_files:

            try:

                content = file.read_text(
                    encoding="utf-8",
                    errors="ignore"
                )

                tree = ast.parse(content)

                for node in ast.walk(tree):

                    if isinstance(node, ast.Import):

                        for item in node.names:
                            imports.add(item.name)

                    elif isinstance(
                        node,
                        ast.ImportFrom
                    ):

                        if node.module:
                            imports.add(
                                node.module
                            )

            except Exception as e:

                syntax_errors.append(
                    {
                        "file": str(file),
                        "error": str(e)
                    }
                )

        try:
            audit_logger.project_scan(
                str(project)
            )
        except Exception:
            pass

        return {
            "project": str(project),
            "python_files": len(py_files),
            "imports": sorted(
                list(imports)
            ),
            "syntax_errors": syntax_errors
        }

    # ==========================================
    # PROJECT HEALTH
    # ==========================================

    def health_score(
        self,
        scan_result
    ):

        score = 100

        score -= (
            len(
                scan_result.get(
                    "syntax_errors",
                    []
                )
            ) * 10
        )

        return max(score, 0)

    # ==========================================
    # BACKUP
    # ==========================================

    def backup_project(self, path):

        backup = (
            backup_manager
            .create_project_backup(path)
        )

        try:
            audit_logger.backup_created(
                backup
            )
        except Exception:
            pass

        return backup

    # ==========================================
    # LIST
    # ==========================================

    def list_projects(self):

        projects = {}

        for key, value in (
            self.memory
            .list_memory()
            .items()
        ):

            if key.startswith(
                "project_"
            ):

                projects[
                    key.replace(
                        "project_",
                        ""
                    )
                ] = value

        return projects

    # ==========================================
    # HEALTH
    # ==========================================

    def health(self):

        return {
            "status": "online",
            "platform": os.name
        }


try:
    project = LazyProxy(
        ProjectAgent
    )

except Exception:
    project = ProjectAgent()


if __name__ == "__main__":

    agent = ProjectAgent()

    print(
        agent.health()
    )