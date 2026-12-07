from dataclasses import dataclass

from ..domain.operation_result import Failure, OperationResult


@dataclass(frozen=True)
class Message:
    message: str


@dataclass(frozen=True)
class WebResponse:
    statusCode: int
    body: object


class AgrofarmWebView:
    def read(self, result: OperationResult) -> WebResponse:
        if result.success:
            records = [
                {
                    "operationId": record.operation_id,
                    "operationType": record.operation_type,
                    "status": record.status,
                    "fieldId": record.field_id,
                }
                for record in result.operations
            ]
            return WebResponse(200, records)
        return self._error(result)

    def created(self, result: OperationResult) -> WebResponse:
        return WebResponse(201, Message(result.message)) if result.success else self._error(result)

    def updated(self, result: OperationResult) -> WebResponse:
        return WebResponse(200, Message(result.message)) if result.success else self._error(result)

    def deleted(self, result: OperationResult) -> WebResponse:
        return WebResponse(200, Message(result.message)) if result.success else self._error(result)

    def invalid_request(self, message: str) -> WebResponse:
        return WebResponse(400, Message(message))

    def _error(self, result: OperationResult) -> WebResponse:
        status = {
            Failure.INVALID_DATA: 400,
            Failure.NOT_FOUND: 404,
            Failure.CONFLICT: 409,
            Failure.STORAGE: 503,
            Failure.NONE: 200,
        }[result.failure]
        return WebResponse(status, Message(result.message))
