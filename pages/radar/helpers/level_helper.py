TRANSITION_LEVEL_FL = 70


def format_level(altitude_ft: int) -> str:
    if altitude_ft >= TRANSITION_LEVEL_FL * 100:
        return f"FL{altitude_ft // 100:03d} / {altitude_ft:,} ft"

    return f"{altitude_ft:,} ft"
