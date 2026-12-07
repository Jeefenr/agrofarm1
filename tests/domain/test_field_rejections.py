import math

from agrofarm.domain.field import Field
from agrofarm.domain.operation_record import OperationRecord
from agrofarm.domain.tech_operation import TechOperation


class FakeStore:
    def __init__(self):
        self.records = []

    def read(self):
        return list(self.records)

    def create(self, record):
        self.records.append(record)
        return True

    def update(self, operation_id, operation_type):
        for index, record in enumerate(self.records):
            if record.operation_id == operation_id:
                self.records[index] = OperationRecord(operation_id, operation_type, record.status, record.field_id)
                return True
        return False

    def delete(self, operation_id):
        for record in self.records:
            if record.operation_id == operation_id:
                self.records.remove(record)
                return True
        return False


def test_crop_plan_rejection_preserves_previous_plan():
    field = Field("F-01", "Північне поле", FakeStore())
    field.assign_crop_plan("Весна", "Пшениця")

    field.assign_crop_plan("", "Кукурудза")

    assert field.crop_by_season == {"Весна": "Пшениця"}


def test_harvest_rejections_preserve_totals_and_receipts():
    field = Field("F-01", "Північне поле", FakeStore())

    assert field.validate_harvest("", "Весна", 10).is_present()
    assert field.validate_harvest("R-1", "", 10).is_present()
    assert field.validate_harvest("R-1", "Весна", 0).is_present()
    assert field.validate_harvest("R-1", "Весна", -1).is_present()
    assert field.validate_harvest("R-1", "Весна", math.inf).is_present()
    assert not field.validate_harvest("R-1", "Весна", 10).is_present()

    assert field.record_harvest("R-1", "Весна", 10)
    assert field.validate_harvest("R-1", "Літо", 20).is_present()
    assert field.validate_harvest("R-2", "Весна", 10).is_present()
    assert field.get_harvest_for_season("Весна") == 10


def test_operation_owner_rejections_preserve_collections():
    first_store = FakeStore()
    second_store = FakeStore()
    first = Field("F-01", "Перше поле", first_store)
    second = Field("F-02", "Друге поле", second_store)
    operation = TechOperation("OP-1", "Оранка")
    operation.assign_to(second)

    result = first.create_operation(operation)

    assert not result.success
    assert first.operations == []
    assert first_store.records == []
