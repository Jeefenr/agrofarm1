from dataclasses import asdict
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, ConfigDict
from uvicorn import Server, Config

from ..controller.agrofarm_controller import AgrofarmController
from ..view.agrofarm_web_view import AgrofarmWebView, Message
from .agrofarm_web_server import AgrofarmWebServer


class OperationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    operationId: str
    operationType: str


class ErrorMessage(BaseModel):
    message: str


class JavalinAgrofarmWebServer(AgrofarmWebServer):
    def __init__(self) -> None:
        self.app = FastAPI()
        self._uvicorn_server: Server | None = None

    def start(self, controller: AgrofarmController, port: int = 8080) -> None:
        self._bind_routes(controller)
        static_dir = Path(__file__).resolve().parents[1] / "static"
        self.app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
        config = Config(app=self.app, host="0.0.0.0", port=port)
        self._uvicorn_server = Server(config=config)
        self._uvicorn_server.run()

    def stop(self) -> None:
        if self._uvicorn_server is not None:
            self._uvicorn_server.should_exit = True
            self._uvicorn_server = None

    def _bind_routes(self, controller: AgrofarmController) -> None:
        @self.app.exception_handler(Exception)
        async def unhandled_exception_handler(request: Request, exc: Exception):
            return JSONResponse(status_code=500, content={"message": "Внутрішня помилка сервера."})

        @self.app.exception_handler(RequestValidationError)
        async def invalid_request_handler(request: Request, exc: RequestValidationError):
            return JSONResponse(
                status_code=400,
                content={"message": "Некоректний формат JSON-запиту."},
            )

        @self.app.get("/api/agrofarm")
        async def read_operations():
            return self._write(controller.read_operations())

        @self.app.post("/api/agrofarm")
        async def create_operation(request: OperationRequest):
            return self._write(controller.create_operation(request.operationId, request.operationType))

        @self.app.put("/api/agrofarm/{operation_id}")
        async def update_operation(operation_id: str, request: OperationRequest):
            return self._write(controller.update_operation(operation_id, request.operationId, request.operationType))

        @self.app.delete("/api/agrofarm/{operation_id}")
        async def delete_operation(operation_id: str):
            return self._write(controller.delete_operation(operation_id))

    def _write(self, response):
        body = asdict(response.body) if hasattr(response.body, "__dataclass_fields__") else response.body
        if isinstance(response.body, Message):
            body = {"message": response.body.message}
        elif isinstance(body, list):
            body = body
        return JSONResponse(status_code=response.statusCode, content=body)

    def create_app(self, controller: AgrofarmController) -> FastAPI:
        if not any(route.path == "/api/agrofarm" for route in self.app.routes):
            self._bind_routes(controller)
        static_dir = Path(__file__).resolve().parents[1] / "static"
        if not any(getattr(route, "path", None) == "/" for route in self.app.routes):
            self.app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
        return self.app
