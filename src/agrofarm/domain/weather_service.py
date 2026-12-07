class WeatherService:
    def __init__(self, forecast_available: bool) -> None:
        self.forecast_available = forecast_available

    def getModeledContext(self, field_id: str, season: str) -> str | None:
        if not self.forecast_available or field_id is None or season is None or not str(season).strip():
            return None
        return f"Модельований погодний контекст для сезону {season}"

    get_modeled_context = getModeledContext
