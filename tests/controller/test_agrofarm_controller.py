from agrofarm.controller.agrofarm_controller import AgrofarmController
from agrofarm.domain.operation_result import Failure, OperationResult
from agrofarm.view.agrofarm_web_view import AgrofarmWebView


class FakeField:
    def read_operations(self):
        return OperationResult.read_success(())

    def create_operation(self, operation):
        return OperationResult.success("Технічну операцію додано.")

    def update_operation(self, operation_id, operation):
        return OperationResult.success("Тип технічної операції змінено.")

    def delete_operation(self, operation_id):
        return OperationResult.success("Технічну операцію видалено.")


def test_controller_delegates_without_http_or_sql():
    controller = AgrofarmController(FakeField(), AgrofarmWebView())
    assert controller.read_operations().statusCode == 200
    assert controller.create_operation("OP-1", "Оранка").statusCode == 201
    assert controller.update_operation("OP-1", "OP-1", "Сівба").statusCode == 200
    assert controller.delete_operation("OP-1").statusCode == 200


def test_controller_rejects_invalid_data_and_id_mismatch():
    controller = AgrofarmController(FakeField(), AgrofarmWebView())
    assert controller.create_operation("", "Оранка").statusCode == 400
    mismatch = controller.update_operation("OP-1", "OP-2", "Сівба")
    assert mismatch.statusCode == 409
