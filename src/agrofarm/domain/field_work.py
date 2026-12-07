from enum import Enum


class FieldWorkStatus(Enum):
    PLANNED = "PLANNED"
    COMPLETED = "COMPLETED"


class FieldWork:
    def __init__(self, field, season: str, operation, weather_service) -> None:
        self.field = field
        self.season = season
        self.operation = operation
        self.weather_service = weather_service
        self.status = FieldWorkStatus.PLANNED

    def complete(self) -> bool:
        if self.status != FieldWorkStatus.PLANNED:
            print("Польову роботу вже виконано.")
            return False
        if self.field is None:
            return self._reject("не задано поле")
        if self.season is None or not str(self.season).strip():
            return self._reject("не задано сезон")
        if self.operation is None:
            return self._reject("не задано тип операції")
        if not self.field.has_operation(self.operation):
            return self._reject("операція не належить вибраному полю")

        modeled_context = (
            None if self.weather_service is None
            else self.weather_service.get_modeled_context(self.field.field_id, self.season)
        )
        if modeled_context is not None:
            print(modeled_context + ".")
        else:
            print("Модельований прогноз недоступний; фактичні погодні умови не визначено.")
        self.operation.plan()
        self.status = FieldWorkStatus.COMPLETED
        print(f"Польову роботу для поля «{self.field.name}» завершено; стан: ВИКОНАНО.")
        return True

    def getStatus(self) -> FieldWorkStatus:
        return self.status

    get_status = getStatus

    def _reject(self, reason: str) -> bool:
        print(f"Не вдалося завершити польову роботу: {reason}. Стан лишається ЗАПЛАНОВАНО.")
        return False
