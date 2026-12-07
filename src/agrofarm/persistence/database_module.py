import shutil
import sqlite3
from pathlib import Path

from .sqlite_tech_operation_store import SQLiteTechOperationStore


class DatabaseModule:
    def __init__(self, data_dir: str | Path = "data",
                 database_name: str = "agrofarm.db",
                 java_database: str | Path = "target/agrofarm.db") -> None:
        self.data_dir = Path(data_dir)
        self.database_path = self.data_dir / database_name
        self.java_database = Path(java_database)

    def create_store(self) -> SQLiteTechOperationStore:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        if not self.database_path.exists() and self.java_database.exists():
            shutil.copy2(self.java_database, self.database_path)
        connection = sqlite3.connect(self.database_path, check_same_thread=False)
        return SQLiteTechOperationStore(connection)

    def open_connection(self) -> sqlite3.Connection:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        if not self.database_path.exists() and self.java_database.exists():
            shutil.copy2(self.java_database, self.database_path)
        return sqlite3.connect(self.database_path, check_same_thread=False)
