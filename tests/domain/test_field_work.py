from agrofarm.domain.field import Field
from agrofarm.domain.field_work import FieldWork, FieldWorkStatus
from agrofarm.domain.tech_operation import TechOperation
from agrofarm.domain.weather_service import WeatherService


class FakeStore:
    def read(self):
        return []

    def create(self, record):
        return True

    def update(self, operation_id, operation_type):
        return True

    def delete(self, operation_id):
        return True


def test_field_work_rejection_and_completion_are_stateful():
    field = Field("F-01", "Північне поле", FakeStore())
    operation = TechOperation("OP-1", "Оранка")

    rejected = FieldWork(field, "Весна", operation, WeatherService(False))
    assert not rejected.complete()
    assert rejected.status == FieldWorkStatus.PLANNED

    field.add_operation(operation)
    completed = FieldWork(field, "Весна", operation, WeatherService(True))
    assert completed.complete()
    assert completed.status == FieldWorkStatus.COMPLETED
    assert not completed.complete()
