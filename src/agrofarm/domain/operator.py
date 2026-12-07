from .farm_participant import FarmParticipant
from .field_work import FieldWork


class Operator(FarmParticipant):
    def __init__(self, participant_id: str, name: str, weather_service) -> None:
        super().__init__(participant_id, name)
        self.active_season = None
        self.weather_service = weather_service

    def selectSeason(self, season: str) -> None:
        self.active_season = season

    select_season = selectSeason

    def planFieldWork(self, field, season: str, operation) -> FieldWork:
        selected_season = self.active_season if season is None else season
        print("Механізатор планує польову роботу на сезон "
              + ("(не задано)" if selected_season is None else str(selected_season)) + ".")
        return FieldWork(field, selected_season, operation, self.weather_service)

    plan_field_work = planFieldWork

    def recordFieldWork(self, work: FieldWork) -> None:
        if work is None:
            print("Не вдалося зафіксувати польову роботу: роботу не задано.")
            return
        work.complete()

    record_field_work = recordFieldWork
