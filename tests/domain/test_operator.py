from agrofarm.domain.field import Field
from agrofarm.domain.field_work import FieldWorkStatus
from agrofarm.domain.operator import Operator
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


def test_operator_plans_field_work_with_weather_service():
    field = Field("F-01", "Північне поле", FakeStore())
    operation = TechOperation("OP-1", "Оранка")
    field.add_operation(operation)
    operator = Operator("O-1", "Механізатор", WeatherService(False))
    operator.select_season("Весна")

    work = operator.plan_field_work(field, None, operation)

    assert work.season == "Весна"
    assert work.status == FieldWorkStatus.PLANNED
