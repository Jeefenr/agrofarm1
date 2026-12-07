from agrofarm.infrastructure.agrofarm_web_server import AgrofarmWebServer
from agrofarm.infrastructure.javalin_agrofarm_web_server import JavalinAgrofarmWebServer


def test_fastapi_server_is_the_web_server_adapter():
    server = JavalinAgrofarmWebServer()

    assert isinstance(server, AgrofarmWebServer)
    assert server.app is not None
