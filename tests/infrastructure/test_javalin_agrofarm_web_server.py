import sqlite3
import tempfile

from fastapi.testclient import TestClient

from agrofarm.controller.agrofarm_controller import AgrofarmController
from agrofarm.domain.field import Field
from agrofarm.infrastructure.javalin_agrofarm_web_server import JavalinAgrofarmWebServer
from agrofarm.persistence.sqlite_tech_operation_store import SQLiteTechOperationStore
from agrofarm.view.agrofarm_web_view import AgrofarmWebView


def build_client():
    directory = tempfile.TemporaryDirectory()
    connection = sqlite3.connect(directory.name + "/test.db", check_same_thread=False)
    store = SQLiteTechOperationStore(connection)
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
