from agrofarm.infrastructure.agrofarm_web_module import AgrofarmWebModule
from agrofarm.infrastructure.javalin_agrofarm_web_server import JavalinAgrofarmWebServer


def test_web_module_binds_fastapi_adapter():
    server = AgrofarmWebModule.create_server()
    assert isinstance(server, JavalinAgrofarmWebServer)
