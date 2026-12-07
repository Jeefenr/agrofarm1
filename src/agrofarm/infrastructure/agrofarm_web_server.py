from abc import ABC, abstractmethod


class AgrofarmWebServer(ABC):
    @abstractmethod
    def start(self, controller, port: int) -> None:
        pass

    @abstractmethod
    def stop(self) -> None:
        pass
