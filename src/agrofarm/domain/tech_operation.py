import uuid


class TechOperation:
    def __init__(self, operation_id: str | None = None, operation_type: str | None = None) -> None:
        if operation_type is None:
            operation_type = operation_id
            operation_id = str(uuid.uuid4())
        if operation_id is None or not str(operation_id).strip():
            raise ValueError("Ідентифікатор операції не може бути порожнім.")
        if operation_type is None or not str(operation_type).strip():
            raise ValueError("Тип операції не може бути порожнім.")
        self.operation_id = str(operation_id)
        self.operation_type = str(operation_type)
        self.status = "NOT_PLANNED"
        self.owner = None

    def plan(self) -> None:
        self.status = "PLANNED"
        print("Змодельовано планування технічної операції: " + self.operation_type + ".")

    def changeType(self, operation_type: str) -> None:
        self.change_type(operation_type)

    def change_type(self, operation_type: str) -> None:
        if operation_type is None or not str(operation_type).strip():
            raise ValueError("Тип операції не може бути порожнім.")
        self.operation_type = str(operation_type)

    def assignTo(self, field) -> None:
        self.assign_to(field)

    def assign_to(self, field) -> None:
        if self.owner is not None and self.owner is not field:
            raise RuntimeError("Технічна операція вже належить іншому полю.")
        self.owner = field

    def belongsTo(self, field) -> bool:
        return self.belongs_to(field)

    def belongs_to(self, field) -> bool:
        return self.owner is field

    def canBeAssignedTo(self, field) -> bool:
        return self.owner is None or self.owner is field

    def getOperationId(self) -> str:
        return self.operation_id

    def getOperationType(self) -> str:
        return self.operation_type

    def getStatus(self) -> str:
        return self.status
