import math


def get_localizer_geometry(
    runway: dict,
    runway_end: int,
) -> tuple[tuple[float, float], tuple[float, float]]:
    threshold = runway[f"threshold_{runway_end}_converted"]
    other_threshold = runway[f"threshold_{3 - runway_end}_converted"]
    magnetic_heading = runway.get(f"magnetic_heading_{runway_end}")

    if magnetic_heading not in (None, ""):
        outbound_heading = math.radians((float(magnetic_heading) + 180) % 360)
        direction = (math.sin(outbound_heading), math.cos(outbound_heading))
        return threshold, direction

    direction_x = threshold[0] - other_threshold[0]
    direction_y = threshold[1] - other_threshold[1]
    runway_length = math.hypot(direction_x, direction_y)
    if runway_length == 0:
        raise ValueError("Cannot determine localizer direction for zero-length runway")
    return threshold, (direction_x / runway_length, direction_y / runway_length)
