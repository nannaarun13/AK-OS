from pathlib import Path
from datetime import datetime
import shutil


class BackupManager:
    def __init__(self, backup_root="backups"):
        self.backup_root = Path(backup_root)
        self.backup_root.mkdir(parents=True, exist_ok=True)

    def create_file_backup(self, file_path: str) -> str:
        """
        Backup a single file.
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(file_path)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        backup_dir = self.backup_root / "files"
        backup_dir.mkdir(parents=True, exist_ok=True)

        backup_file = backup_dir / f"{file_path.stem}_{timestamp}{file_path.suffix}"

        shutil.copy2(file_path, backup_file)

        return str(backup_file)

    def create_project_backup(self, project_path: str) -> str:
        """
        Backup entire project folder.
        """
        project_path = Path(project_path)

        if not project_path.exists():
            raise FileNotFoundError(project_path)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        destination = self.backup_root / f"{project_path.name}_{timestamp}"

        shutil.copytree(project_path, destination)

        return str(destination)

    def restore_file(self, backup_file: str, destination: str) -> str:
        """
        Restore backup file.
        """
        backup_file = Path(backup_file)
        destination = Path(destination)

        if not backup_file.exists():
            raise FileNotFoundError(backup_file)

        shutil.copy2(backup_file, destination)

        return str(destination)

    def list_backups(self) -> list:
        """
        Return all available backups.
        """
        if not self.backup_root.exists():
            return []

        return [str(item) for item in self.backup_root.rglob("*") if item.is_file() or item.is_dir()]

    def latest_backup(self) -> str | None:
        """
        Return newest backup.
        """
        backups = list(self.backup_root.rglob("*"))

        if not backups:
            return None

        backups.sort(key=lambda x: x.stat().st_mtime, reverse=True)

        return str(backups[0])


# Singleton instance
backup_manager = BackupManager()
