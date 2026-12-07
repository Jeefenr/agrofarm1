from agrofarm.domain.weather_service import WeatherService


def test_weather_service_only_returns_modeled_context_when_available():
    unavailable = WeatherService(False)
    available = WeatherService(True)

    assert unavailable.get_modeled_context("F-01", "Весна") is None
    assert available.get_modeled_context("F-01", "Весна") == "Модельований погодний контекст для сезону Весна"
    assert available.get_modeled_context("F-01", "") is None
