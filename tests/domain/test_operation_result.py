from agrofarm.domain.operation_result import Failure, OperationResult


def test_operation_result_has_no_http_status_and_preserves_category():
    result = OperationResult.failure(Failure.STORAGE, "Сховище недоступне.")

    assert not result.success
    assert result.failure == Failure.STORAGE
    assert result.message == "Сховище недоступне."
    assert not hasattr(result, "statusCode")
