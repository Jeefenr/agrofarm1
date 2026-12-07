from agrofarm.domain.agronomist import Agronomist
from agrofarm.domain.field import Field


class FakeStore:
    def read(self):
        return []

    def create(self, record):
        return True

    def update(self, operation_id, operation_type):
        return True

    def delete(self, operation_id):
        return True


def test_agronomist_selects_season_and_plans_crop():
    field = Field("F-01", "Північне поле", FakeStore())
    agronomist = Agronomist("A-1", "Агроном")
    agronomist.select_season("Весна")

    agronomist.plan_crop_rotation(field, "Весна", "Пшениця")

    assert field.crop_by_season["Весна"] == "Пшениця"
