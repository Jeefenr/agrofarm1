from agrofarm.domain.crop_yield_analysis import CropYieldAnalysis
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


def test_yield_analysis_does_not_invent_zero_yield():
    field = Field("F-01", "Північне поле", FakeStore())
    analysis = CropYieldAnalysis()

    assert analysis.analyze_season("Весна", [field]) == "Немає облікованих даних урожаю за сезон Весна."
