import locale


class CropYieldAnalysis:
    def hasDataForSeason(self, season: str, fields: list) -> bool:
        if season is None or not str(season).strip() or fields is None:
            return False
        return any(field is not None and field.hasHarvestForSeason(season) for field in fields)

    has_data_for_season = hasDataForSeason

    def analyzeSeason(self, season: str, fields: list) -> str:
        if not self.hasDataForSeason(season, fields):
            return f"Немає облікованих даних урожаю за сезон {season}."
        lines = [f"Порівняння врожайності за сезон {season}:"]
        for field in fields:
            if field is None:
                continue
            amount = field.getHarvestForSeason(season)
            if amount is not None:
                lines.append(f"Поле «{field.getName()}» — {amount:.2f}")
        return "\n".join(lines)

    analyze_season = analyzeSeason
