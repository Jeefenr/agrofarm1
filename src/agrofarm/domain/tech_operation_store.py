from typing import Protocol

from .operation_record import OperationRecord


class TechOperationStore(Protocol):
    def read(self) -> list[OperationRecord]:
        ...

    def create(self, record: OperationRecord) -> bool:
        ...

    def update(self, operation_id: str, operation_type: str) -> bool:
        ...

    def delete(self, operation_id: str) -> bool:
        ...
