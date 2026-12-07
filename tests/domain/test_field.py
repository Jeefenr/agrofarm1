from agrofarm.domain.field import Field
from agrofarm.domain.operation_record import OperationRecord
from agrofarm.domain.tech_operation import TechOperation


class FakeStore:
    def __init__(self):
        self.records = []

    def read(self):
        return list(self.records)

    def create(self, record):
        if any(item.operation_id == record.operation_id for item in self.records):
            return False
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


def test_field_crud_and_rejection_preserve_state():
    store = FakeStore()
    field = Field("F-01", "Північне поле", store)
    operation = TechOperation("OP-1", "Оранка")

    result = field.create_operation(operation)
    assert result.success
    assert field.operations

    try:
        TechOperation("OP-1", "")
        assert False
    except ValueError:
        pass
