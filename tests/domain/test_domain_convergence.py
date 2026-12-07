import math

from agrofarm.domain.agronomist import Agronomist
from agrofarm.domain.crop_yield_analysis import CropYieldAnalysis
from agrofarm.domain.field import Field
from agrofarm.domain.field_work import FieldWork, FieldWorkStatus
from agrofarm.domain.operation_record import OperationRecord
from agrofarm.domain.operation_result import Failure, OperationResult
from agrofarm.domain.operator import Operator
from agrofarm.domain.storekeeper import Storekeeper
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


def test_tech_operation_validation_and_state():
    operation = TechOperation("OP-1", "Оранка")
    assert operation.status == "NOT_PLANNED"
    operation.plan()
    assert operation.status == "PLANNED"
    try:
        operation.change_type("")
        assert False
    except ValueError:
        pass
    assert operation.operation_type == "Оранка"


def test_operation_record_and_result():
    record = OperationRecord("OP-1", "Оранка", "NOT_PLANNED", "F-01")
    assert record.operation_id == "OP-1"
    result = OperationResult.failure(Failure.INVALID_DATA, "Невірно")
    assert not result.success
    assert result.failure == Failure.INVALID_DATA
    assert not hasattr(result, "statusCode")


def test_fieldwork_rejection_preserves_planned_status():
    field = Field("F-01", "Північне поле", FakeStore())
    operation = TechOperation("OP-1", "Оранка")
    work = FieldWork(field, "Весна", operation, WeatherService(False))
    assert not work.complete()
    assert work.status == FieldWorkStatus.PLANNED


def test_fieldwork_completion_changes_status_once():
    field = Field("F-01", "Північне поле", FakeStore())
    operation = TechOperation("OP-1", "Оранка")
    field.add_operation(operation)
    work = FieldWork(field, "Весна", operation, WeatherService(True))
    assert work.complete()
    assert work.status == FieldWorkStatus.COMPLETED
    assert not work.complete()


def test_additional_domain_entities():
    field = Field("F-01", "Північне поле", FakeStore())
    agronomist = Agronomist("A-1", "Агроном")
    agronomist.select_season("Весна")
    agronomist.plan_crop_rotation(field, "Весна", "Пшениця")
    assert field.crop_by_season["Весна"] == "Пшениця"

    operator = Operator("O-1", "Механізатор", WeatherService(False))
    operator.select_season("Весна")
    work = operator.plan_field_work(field, None, TechOperation("OP-1", "Оранка"))
    assert work.season == "Весна"

    storekeeper = Storekeeper("S-1", "Кладовщик")
    assert not storekeeper.record_harvest(field, "Весна", "", 10)
    rejection = field.validate_harvest("R-1", "Весна", math.inf)
    assert rejection.is_present()
    assert not field.recorded_harvest_keys

    assert CropYieldAnalysis().analyze_season("Весна", []) == "Немає облікованих даних урожаю за сезон Весна."
