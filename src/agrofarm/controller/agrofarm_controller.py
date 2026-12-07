from ..domain.operation_result import Failure, OperationResult
from ..domain.tech_operation import TechOperation
from ..view.agrofarm_web_view import AgrofarmWebView


class AgrofarmController:
    def __init__(self, field, view: AgrofarmWebView) -> None:
        if field is None:
            raise ValueError("Поле не задано.")
        if view is None:
            raise ValueError("Вигляд не задано.")
        self.field = field
        self.view = view

    def readOperations(self):
        return self.view.read(self.field.read_operations())

    read_operations = readOperations

    def createOperation(self, operation_id: str, operation_type: str):
        try:
            operation = TechOperation(operation_id, operation_type)
            return self.view.created(self.field.create_operation(operation))
        except (ValueError, TypeError) as error:
            return self.view.invalid_request(str(error))

    create_operation = createOperation

    def updateOperation(self, path_operation_id: str, operation_id: str, operation_type: str):
        try:
            if path_operation_id is None or not str(path_operation_id).strip():
                return self.view.invalid_request("Потрібно вказати ідентифікатор і тип технічної операції.")
            if operation_id is None or not str(operation_id).strip():
                return self.view.invalid_request("Потрібно вказати ідентифікатор і тип технічної операції.")
            if str(path_operation_id) != str(operation_id):
                result = OperationResult.failure(
                    Failure.CONFLICT,
                    "Ідентифікатор технічної операції змінювати заборонено.",
                )
                return self.view.updated(result)
            operation = TechOperation(operation_id, operation_type)
            return self.view.updated(self.field.update_operation(path_operation_id, operation))
        except (ValueError, TypeError) as error:
            return self.view.invalid_request(str(error))

    update_operation = updateOperation

    def deleteOperation(self, operation_id: str):
        return self.view.deleted(self.field.delete_operation(operation_id))

    delete_operation = deleteOperation
