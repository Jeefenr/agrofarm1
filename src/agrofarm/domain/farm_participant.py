from abc import ABC, abstractmethod


class FarmParticipant(ABC):
    def __init__(self, participant_id: str, name: str) -> None:
        self.participant_id = participant_id
        self.name = name

    def getName(self) -> str:
        return self.name

    get_name = getName

    def getParticipantId(self) -> str:
        return self.participant_id

    get_participant_id = getParticipantId

    @abstractmethod
    def selectSeason(self, season: str) -> None:
        raise NotImplementedError
