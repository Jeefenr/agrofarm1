import math
from typing import Optional

from .operation_record import OperationRecord
from .operation_result import Failure, OperationResult
from .tech_operation import TechOperation
from .tech_operation_store import TechOperationStore


class Field:
    def __init__(self, field_id: str = "F-01", name: str = "Північне поле",
                 operation_store: TechOperationStore | None = None) -> None:
        if field_id is None or not str(field_id).strip():
            raise ValueError("Ідентифікатор поля не може бути порожнім.")
        if name is None or not str(name).strip():
            raise ValueError("Назва поля не може бути порожньою.")
        if operation_store is None:
            raise ValueError("Сховище операцій не задано.")
        self.field_id = str(field_id)
        self.name = str(name)
        self.operation_store = operation_store
        self.operations: list[TechOperation] = []
        self.crop_by_season: dict[str, str] = {}
        self.harvest_by_season: dict[str, float] = {}
        self.recorded_receipt_ids: set[str] = set()
        self.recorded_harvest_keys: set[str] = set()

    def assignCropPlan(self, season: str, crop: str) -> None:
        self.assign_crop_plan(season, crop)

    def assign_crop_plan(self, season: str, crop: str) -> None:
        if season is None or not str(season).strip() or crop is None or not str(crop).strip():
            print("Не вдалося запланувати культуру: потрібно вказати сезон і культуру.")
            return
        self.crop_by_season[str(season)] = str(crop)
        print(f"Для поля «{self.name}» на сезон {season} заплановано культуру «{crop}».")

    def addOperation(self, operation: TechOperation) -> None:
        if operation is None:
            raise ValueError("Технічну операцію не задано.")
        operation.assign_to(self)
        if operation not in self.operations:
            self.operations.append(operation)

    add_operation = addOperation

    def hasOperation(self, operation: TechOperation) -> bool:
        return operation is not None and operation.belongs_to(self) and operation in self.operations

    has_operation = hasOperation

    def readOperations(self) -> OperationResult:
        return self.read_operations()

    def read_operations(self) -> OperationResult:
        try:
            records = self.operation_store.read()
            self.operations.clear()
            for record in records:
                if self.field_id == record.field_id:
                    operation = TechOperation(record.operation_id, record.operation_type)
                    operation.status = record.status
                    operation.assign_to(self)
                    self.operations.append(operation)
            return OperationResult.read_success(records)
        except Exception:
            return OperationResult.failure(Failure.STORAGE, "Не вдалося прочитати технічні операції зі сховища.")

    def createOperation(self, operation: TechOperation) -> OperationResult:
        return self.create_operation(operation)

    def create_operation(self, operation: TechOperation) -> OperationResult:
        if operation is None:
            return OperationResult.failure(Failure.INVALID_DATA, "Технічну операцію не задано.")
        if not operation.canBeAssignedTo(self):
            return OperationResult.failure(Failure.CONFLICT, "Технічна операція вже належить іншому полю.")
        record = OperationRecord(operation.operation_id, operation.operation_type, "NOT_PLANNED", self.field_id)
        try:
            if not self.operation_store.create(record):
                return OperationResult.failure(Failure.CONFLICT, "Технічну операцію з таким ідентифікатором уже додано.")
            operation.assign_to(self)
            self.operations = [item for item in self.operations if item.operation_id != operation.operation_id]
            self.operations.append(operation)
            return OperationResult.success("Технічну операцію додано.")
        except Exception:
            return OperationResult.failure(Failure.STORAGE, "Не вдалося додати технічну операцію до сховища.")

    def updateOperation(self, operation_id: str, updated_operation: TechOperation) -> OperationResult:
        return self.update_operation(operation_id, updated_operation)

    def update_operation(self, operation_id: str, updated_operation: TechOperation) -> OperationResult:
        if operation_id is None or not str(operation_id).strip() or updated_operation is None:
            return OperationResult.failure(Failure.INVALID_DATA, "Потрібно вказати ідентифікатор і тип технічної операції.")
        if operation_id != updated_operation.operation_id:
            return OperationResult.failure(Failure.CONFLICT, "Ідентифікатор технічної операції змінювати заборонено.")
        try:
            existing = self._find_owned_record(operation_id)
            if existing is None:
                return OperationResult.failure(Failure.NOT_FOUND, "Технічну операцію не знайдено.")
            if not self.operation_store.update(operation_id, updated_operation.operation_type):
                return OperationResult.failure(Failure.NOT_FOUND, "Технічну операцію не знайдено.")
            operation = self._find_cached_operation(operation_id)
            if operation is None:
                operation = TechOperation(operation_id, updated_operation.operation_type)
                operation.assign_to(self)
                self.operations.append(operation)
            else:
                operation.change_type(updated_operation.operation_type)
            return OperationResult.success("Тип технічної операції змінено.")
        except Exception:
            return OperationResult.failure(Failure.STORAGE, "Не вдалося змінити технічну операцію у сховищі.")

    def deleteOperation(self, operation_id: str) -> OperationResult:
        return self.delete_operation(operation_id)

    def delete_operation(self, operation_id: str) -> OperationResult:
        if operation_id is None or not str(operation_id).strip():
            return OperationResult.failure(Failure.INVALID_DATA, "Ідентифікатор технічної операції не може бути порожнім.")
        try:
            if self._find_owned_record(operation_id) is None or not self.operation_store.delete(operation_id):
                return OperationResult.failure(Failure.NOT_FOUND, "Технічну операцію не знайдено.")
            self.operations = [item for item in self.operations if item.operation_id != operation_id]
            return OperationResult.success("Технічну операцію видалено.")
        except Exception:
            return OperationResult.failure(Failure.STORAGE, "Не вдалося видалити технічну операцію зі сховища.")

    def _find_owned_record(self, operation_id: str) -> OperationRecord | None:
        for record in self.operation_store.read():
            if record.operation_id == operation_id and record.field_id == self.field_id:
                return record
        return None

    def _find_cached_operation(self, operation_id: str) -> TechOperation | None:
        return next((item for item in self.operations if item.operation_id == operation_id), None)

    def recordHarvest(self, receipt_id: str, season: str, quantity: float, source_note: str | None = None) -> bool:
        if self.validateHarvest(receipt_id, season, quantity).is_present():
            return False
        self.recorded_receipt_ids.add(receipt_id)
        self.recorded_harvest_keys.add(self._harvest_key(season, quantity))
        self.harvest_by_season[season] = self.harvest_by_season.get(season, 0.0) + quantity
        return True

    record_harvest = recordHarvest

    def validateHarvest(self, receipt_id: str, season: str, quantity: float) -> "Rejection":
        if season is None or not str(season).strip():
            return Rejection("не вказано сезон")
        if receipt_id is None or not str(receipt_id).strip():
            return Rejection("не вказано ідентифікатор квитанції")
        try:
            numeric_quantity = float(quantity)
        except (TypeError, ValueError):
            return Rejection("кількість має бути додатною")
        if not math.isfinite(numeric_quantity) or numeric_quantity <= 0:
            return Rejection("кількість має бути додатною")
        if receipt_id in self.recorded_receipt_ids:
            return Rejection("ідентифікатор квитанції вже обліковано")
        if self._harvest_key(season, quantity) in self.recorded_harvest_keys:
            return Rejection("таке надходження поля за сезон і кількістю вже обліковано")
        return Rejection()

    validate_harvest = validateHarvest

    def getHarvestForSeason(self, season: str) -> float | None:
        return self.harvest_by_season.get(season)

    get_harvest_for_season = getHarvestForSeason

    def hasHarvestForSeason(self, season: str) -> bool:
        return season in self.harvest_by_season

    has_harvest_for_season = hasHarvestForSeason

    def getFieldId(self) -> str:
        return self.field_id

    get_field_id = getFieldId

    def getName(self) -> str:
        return self.name

    get_name = getName

    def _harvest_key(self, season: str, quantity: float) -> str:
        return f"{self.field_id}\0{season}\0{float(quantity).hex()}"


class Rejection:
    def __init__(self, value: str | None = None) -> None:
        self.value = value

    def is_present(self) -> bool:
        return self.value is not None

    def isPresent(self) -> bool:
        return self.is_present()

    def get(self) -> str | None:
        return self.value
