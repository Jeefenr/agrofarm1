from .config.field_identity_module import FieldIdentityModule
from .controller.agrofarm_controller import AgrofarmController
from .domain.field import Field
from .infrastructure.agrofarm_web_module import AgrofarmWebModule
from .persistence.database_module import DatabaseModule
from .view.agrofarm_web_view import AgrofarmWebView


def create_app():
    database = DatabaseModule()
    store = database.create_store()
    identity = FieldIdentityModule()
    field = Field(identity.field_id, identity.field_name, store)
    controller = AgrofarmController(field, AgrofarmWebView())
    server = AgrofarmWebModule.create_server()
    return server.create_app(controller)


def main() -> None:
    database = DatabaseModule()
    store = database.create_store()
    identity = FieldIdentityModule()
    field = Field(identity.field_id, identity.field_name, store)
    controller = AgrofarmController(field, AgrofarmWebView())
    server = AgrofarmWebModule.create_server()
    print("Вебсервер AgroFarm запущено: http://localhost:8080/")
    server.start(controller, 8080)


if __name__ == "__main__":
    main()
