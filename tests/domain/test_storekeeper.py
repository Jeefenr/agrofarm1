from agrofarm.domain.field import Field
from agrofarm.domain.storekeeper import Storekeeper


class FakeStore:
    def read(self):
        return []

    def create(self, record):
        return True

    def update(self, operation_id, operation_type):
        return True

    def delete(self, operation_id):
        return True


def test_storekeeper_rejects_invalid_receipt_without_changing_harvest():
    field = Field("F-01", "Північне поле", FakeStore())
    storekeeper = Storekeeper("S-1", "Кладовщик")

    assert not storekeeper.record_harvest(field, "Весна", "", 10)
    assert not field.has_harvest_for_season("Весна")
