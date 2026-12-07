from agrofarm.domain.operation_record import OperationRecord
from agrofarm.domain.operation_result import Failure, OperationResult
from agrofarm.view.agrofarm_web_view import AgrofarmWebView


def test_view_maps_successes_and_external_keys():
    view = AgrofarmWebView()
    record = OperationRecord("OP-1", "Оранка", "NOT_PLANNED", "F-01")
    response = view.read(OperationResult.read_success((record,)))
    assert response.statusCode == 200
    assert response.body == [{
        "operationId": "OP-1",
        "operationType": "Оранка",
        "status": "NOT_PLANNED",
        "fieldId": "F-01",
    }]


def test_view_maps_all_failure_categories():
    view = AgrofarmWebView()
    assert view.read(OperationResult.failure(Failure.STORAGE, "Недоступно")).statusCode == 503
    assert view.created(OperationResult.failure(Failure.INVALID_DATA, "Невірно")).statusCode == 400
    assert view.updated(OperationResult.failure(Failure.NOT_FOUND, "Немає")).statusCode == 404
    assert view.deleted(OperationResult.failure(Failure.CONFLICT, "Конфлікт")).statusCode == 409
