from .crop_yield_analysis import CropYieldAnalysis
from .farm_participant import FarmParticipant


class Agronomist(FarmParticipant):
    def __init__(self, participant_id: str, name: str) -> None:
        super().__init__(participant_id, name)
        self.active_season = None

    def selectSeason(self, season: str) -> None:
        self.active_season = season

    select_season = selectSeason

    def planCropRotation(self, field, season: str, crop: str) -> None:
        if field is None:
            print("Не вдалося запланувати сівозміну: поле не задано.")
            return
        field.assign_crop_plan(season, crop)

    plan_crop_rotation = planCropRotation

    def requestYieldAnalysis(self, analysis: CropYieldAnalysis, season: str, fields: list) -> str:
        selected_season = self.active_season if season is None else season
        result = analysis.analyze_season(selected_season, fields)
        print(result)
        return result

    request_yield_analysis = requestYieldAnalysis
