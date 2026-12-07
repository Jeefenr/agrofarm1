from agrofarm.domain.agronomist import Agronomist
from agrofarm.domain.operator import Operator
from agrofarm.domain.storekeeper import Storekeeper
from agrofarm.domain.weather_service import WeatherService


def test_participants_share_identity_and_selected_season_contract():
    agronomist = Agronomist("A-1", "Агроном")
    operator = Operator("O-1", "Механізатор", WeatherService(False))
    storekeeper = Storekeeper("S-1", "Кладовщик")

    for participant, season in (
        (agronomist, "Весна"),
        (operator, "Літо"),
        (storekeeper, "Осінь"),
    ):
        participant.select_season(season)
        assert participant.active_season == season

    assert agronomist.get_participant_id() == "A-1"
    assert operator.get_name() == "Механізатор"
    assert storekeeper.get_participant_id() == "S-1"
