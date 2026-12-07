from agrofarm.domain.agronomist import Agronomist


def test_work_plan_protocol_accepts_season_selection():
    participant = Agronomist("A-1", "Агроном")

    participant.select_season("Весна")

    assert participant.active_season == "Весна"
