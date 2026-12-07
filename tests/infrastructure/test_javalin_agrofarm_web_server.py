import sqlite3
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

from agrofarm.controller.agrofarm_controller import AgrofarmController
from agrofarm.domain.field import Field
from agrofarm.infrastructure.javalin_agrofarm_web_server import JavalinAgrofarmWebServer
from agrofarm.persistence.sqlite_tech_operation_store import SQLiteTechOperationStore
from agrofarm.view.agrofarm_web_view import AgrofarmWebView


def build_client(store=None):
    directory = tempfile.TemporaryDirectory() if store is None else None
    if store is None:
        connection = sqlite3.connect(directory.name + "/test.db", check_same_thread=False)
        store = SQLiteTechOperationStore(connection)
    else:
        connection = None
    field = Field("F-01", "Північне поле", store)
    controller = AgrofarmController(field, AgrofarmWebView())
    server = JavalinAgrofarmWebServer()
    app = server.create_app(controller)
    return TestClient(app), directory, connection


def test_empty_read_and_crud():
    client, directory, connection = build_client()
    assert client.get("/api/agrofarm").status_code == 200
    assert client.get("/api/agrofarm").json() == []

    created = client.post("/api/agrofarm", json={"operationId": "OP-1", "operationType": "Оранка"})
    assert created.status_code == 201
    assert client.put("/api/agrofarm/OP-1", json={"operationId": "OP-1", "operationType": "Сівба"}).status_code == 200
    assert client.delete("/api/agrofarm/OP-1").status_code == 200

    connection.close()
    directory.cleanup()


def test_crud_rejections_and_state_preserved():
    client, directory, connection = build_client()
    assert client.post("/api/agrofarm", json={"operationId": "", "operationType": "Оранка"}).status_code == 400
    assert client.post("/api/agrofarm", json={"operationId": "OP-1", "operationType": "Оранка"}).status_code == 201
    assert client.post("/api/agrofarm", json={"operationId": "OP-1", "operationType": "Сівба"}).status_code == 409
    assert client.put(
        "/api/agrofarm/OP-1",
        json={"operationId": "OTHER", "operationType": "Сівба"},
    ).status_code == 409
    assert client.put(
        "/api/agrofarm/MISSING",
        json={"operationId": "MISSING", "operationType": "Сівба"},
    ).status_code == 404
    assert client.delete("/api/agrofarm/MISSING").status_code == 404
    assert client.delete("/api/agrofarm/OP-1").status_code == 200
    assert client.get("/api/agrofarm").json() == []
    connection.close()
    directory.cleanup()


def test_invalid_json_extra_fields_and_static_resources():
    client, directory, connection = build_client()
    assert client.post("/api/agrofarm", json={"operationId": "OP-1"}).status_code == 400
    assert client.post(
        "/api/agrofarm",
        json={"operationId": "OP-1", "operationType": "Оранка", "extra": True},
    ).status_code == 400
    assert client.put(
        "/api/agrofarm/OP-1",
        json={"operationId": "OP-1", "operationType": ""},
    ).status_code == 400
    assert client.get("/").status_code == 200
    assert client.get("/script.js").status_code == 200
    assert client.get("/style.css").status_code == 200
    assert client.get("/missing.txt").status_code == 404
    connection.close()
    directory.cleanup()


class BrokenStore:
    def read(self):
        raise sqlite3.OperationalError("база недоступна")

    def create(self, record):
        raise sqlite3.OperationalError("база недоступна")

    def update(self, operation_id, operation_type):
        raise sqlite3.OperationalError("база недоступна")

    def delete(self, operation_id):
        raise sqlite3.OperationalError("база недоступна")


def test_storage_failures_return_503():
    client, directory, connection = build_client(BrokenStore())
    assert client.get("/api/agrofarm").status_code == 503
    assert client.post("/api/agrofarm", json={"operationId": "OP-1", "operationType": "Оранка"}).status_code == 503
    assert client.put("/api/agrofarm/OP-1", json={"operationId": "OP-1", "operationType": "Сівба"}).status_code == 503
    assert client.delete("/api/agrofarm/OP-1").status_code == 503


def test_static_resources_match_java_originals():
    root = Path(__file__).resolve().parents[2]
    for filename in ("index.html", "script.js", "style.css"):
        python_file = root / "src/agrofarm/static" / filename
        java_file = root / "legacy-java/src/main/resources/public" / filename
        assert python_file.read_bytes() == java_file.read_bytes()
