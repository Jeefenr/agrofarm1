import sqlite3

from agrofarm.domain.operation_record import OperationRecord
from agrofarm.persistence.sqlite_tech_operation_store import SQLiteTechOperationStore


def test_crud_and_sorted_read(tmp_path):
    connection = sqlite3.connect(tmp_path / "test.db")
    store = SQLiteTechOperationStore(connection)
    first = OperationRecord("OP-2", "Сівба", "NOT_PLANNED", "F-01")
    second = OperationRecord("OP-1", "Оранка", "NOT_PLANNED", "F-01")

    assert store.create(first)
    assert store.create(second)
    assert [record.operation_id for record in store.read()] == ["OP-1", "OP-2"]
    assert store.update("OP-2", "Збирання")
    assert store.delete("OP-1")
    connection.close()
