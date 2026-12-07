from .javalin_agrofarm_web_server import JavalinAgrofarmWebServer


class AgrofarmWebModule:
    @staticmethod
    def create_server() -> JavalinAgrofarmWebServer:
        return JavalinAgrofarmWebServer()
