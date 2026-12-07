from typing import Protocol


class IWorkPlan(Protocol):
    def selectSeason(self, season: str) -> None:
        ...
