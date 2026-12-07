import sqlite3

from ..domain.operation_record import OperationRecord


class SQLiteTechOperationStore:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection
        self.connection.execute(
            """CREATE TABLE IF NOT EXISTS tech_operations (
                operation_id TEXT PRIMARY KEY NOT NULL,
                operation_type TEXT NOT NULL,
                status TEXT NOT NULL,
                field_id TEXT NOT NULL
            )"""
        )
        self.connection.commit()

    def read(self) -> list[OperationRecord]:
        rows = self.connection.execute(
            "SELECT operation_id, operation_type, status, field_id "
            "FROM tech_operations ORDER BY operation_id"
        ).fetchall()
        return [OperationRecord(*row) for row in rows]

    findAll = read

    def create(self, record: OperationRecord) -> bool:
        cursor = self.connection.execute(
            "INSERT INTO tech_operations (operation_id, operation_type, status, field_id) "
            "VALUES (?, ?, ?, ?) ON CONFLICT(operation_id) DO NOTHING",
            (record.operation_id, record.operation_type, record.status, record.field_id),
        )
        self.connection.commit()
        return cursor.rowcount == 1

    add = create

    def save(self, record: OperationRecord) -> None:
        self.connection.execute(
            "INSERT INTO tech_operations (operation_id, operation_type, status, field_id) "
            "VALUES (?, ?, ?, ?) ON CONFLICT(operation_id) DO UPDATE SET "
            "operation_type = excluded.operation_type, status = excluded.status, field_id = excluded.field_id",
            (record.operation_id, record.operation_type, record.status, record.field_id),
        )
        self.connection.commit()

    def update(self, operation_id: str, operation_type: str) -> bool:
        cursor = self.connection.execute(
            "UPDATE tech_operations SET operation_type = ? WHERE operation_id = ?",
            (operation_type, operation_id),
        )
        self.connection.commit()
        return cursor.rowcount == 1

    updateType = update

    def delete(self, operation_id: str) -> bool:
        cursor = self.connection.execute(
            "DELETE FROM tech_operations WHERE operation_id = ?", (operation_id,)
        )
        self.connection.commit()
        return cursor.rowcount == 1
