from .farm_participant import FarmParticipant


class Storekeeper(FarmParticipant):
    def __init__(self, participant_id: str, name: str) -> None:
        super().__init__(participant_id, name)
        self.active_season = None

    def selectSeason(self, season: str) -> None:
        self.active_season = season

    select_season = selectSeason

    def recordHarvest(self, field, season: str, receipt_id: str, quantity: float) -> bool:
        selected_season = self.active_season if season is None else season
        if field is None:
            print("Надходження відхилено: поле не задано; облік не змінено.")
            return False
        rejection = field.validateHarvest(receipt_id, selected_season, quantity)
        if rejection.is_present():
            print(f"Надходження відхилено: {rejection.get()}; облік не змінено.")
            return False
        recorded = field.recordHarvest(receipt_id, selected_season, quantity)
        if recorded:
            print(f"Надходження врожаю {quantity:.2f} для поля «{field.getName()}» "
                  f"за сезон {selected_season} обліковано.")
        else:
            print("Надходження відхилено; облік не змінено.")
        return recorded

    record_harvest = recordHarvest
