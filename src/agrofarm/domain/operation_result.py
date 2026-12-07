from enum import Enum
from typing import Iterable

from .operation_record import OperationRecord


class Failure(Enum):
    NONE = "NONE"
    INVALID_DATA = "INVALID_DATA"
    NOT_FOUND = "NOT_FOUND"
    CONFLICT = "CONFLICT"
    STORAGE = "STORAGE"


class OperationResult:
    def __init__(self, success: bool, failure: Failure, message: str,
                 operations: Iterable[OperationRecord] = ()) -> None:
        self.success = success
        self.failure = failure
        self.message = message
        self.operations = tuple(operations)

    @staticmethod
    def read_success(operations: Iterable[OperationRecord]) -> "OperationResult":
        return OperationResult(True, Failure.NONE, "Операції завантажено.", operations)

    @staticmethod
    def success(message: str) -> "OperationResult":
        return OperationResult(True, Failure.NONE, message)

    @staticmethod
    def failure(failure: Failure, message: str) -> "OperationResult":
        return OperationResult(False, failure, message)


OperationResult.Failure = Failure
