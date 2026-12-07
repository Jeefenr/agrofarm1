from dataclasses import dataclass


def _require_text(value: str, name: str) -> str:
    if value is None or not str(value).strip():
        raise ValueError(f"{name} не може бути порожнім.")
    return str(value)


@dataclass(frozen=True)
class OperationRecord:
    operation_id: str
    operation_type: str
    status: str
    field_id: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "operation_id", _require_text(self.operation_id, "Ідентифікатор операції"))
        object.__setattr__(self, "operation_type", _require_text(self.operation_type, "Тип операції"))
        object.__setattr__(self, "status", _require_text(self.status, "Стан операції"))
        object.__setattr__(self, "field_id", _require_text(self.field_id, "Ідентифікатор поля"))
