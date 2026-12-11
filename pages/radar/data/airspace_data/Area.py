class Area:
    def __init__(
        self,
        name: str,
        area_type: str,
        coordinates_raw: list[str] | None = None,
        coordinates_converted: list[tuple[float, float]] | None = None,
        limit_low: int | str | None = None,
        limit_high: int | str | None = None,
        highest_alt: int | str | None = None,
        lowest_alt: int | str | None = None,
        center_raw: str | None = None,
        center_converted: tuple[float, float] | None = None,
        radius: float | None = None,
        category: str = "area",
    ):
        self.name = name
        self.type = area_type.lower()
        self.coordinates_raw = coordinates_raw or []
        self.coordinates_converted = coordinates_converted or []
        self.center_raw = center_raw
        self.center_converted = center_converted
        self.radius = radius
        self.limit_low = self._optional_int(limit_low)
        self.limit_high = self._optional_int(limit_high)
        self.highest_alt = self._optional_int(highest_alt)
        self.lowest_alt = self._optional_int(lowest_alt)
        self.category = category

    @staticmethod
    def _optional_int(value: int | str | None) -> int | None:
        return int(value) if value is not None else None
