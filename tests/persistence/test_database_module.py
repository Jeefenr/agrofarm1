import sqlite3

from agrofarm.persistence.database_module import DatabaseModule


def test_database_module_uses_temporary_database(tmp_path):
    module = DatabaseModule(tmp_path, "test.db", tmp_path / "missing.db")
    store = module.create_store()
    assert store.read() == []
    connection = module.open_connection()
    connection.close()


def test_database_module_does_not_overwrite_destination(tmp_path):
    module = DatabaseModule(tmp_path, "agrofarm.db", tmp_path / "legacy.db")
    legacy = module.java_database
    legacy.write_bytes(b"legacy")
    destination = module.database_path
    connection = sqlite3.connect(destination)
    connection.execute("CREATE TABLE existing_marker (value TEXT)")
    connection.commit()
    connection.close()
    module.create_store()
    connection = sqlite3.connect(destination)
    marker = connection.execute(
        "SELECT name FROM sqlite_master WHERE name = 'existing_marker'"
    ).fetchone()
    connection.close()
    assert marker == ("existing_marker",)
