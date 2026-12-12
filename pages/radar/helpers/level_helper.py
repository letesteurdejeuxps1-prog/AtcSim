from pages.Variables import Variables


# Retained as a compatibility alias; formatters read the setting dynamically.
TRANSITION_LEVEL_FL = Variables.transition_level_fl


def format_level(altitude_ft: int) -> str:
    if altitude_ft >= Variables.transition_level_fl * 100:
        return f"FL{altitude_ft // 100:03d}"

    return f"{altitude_ft:,} ft"


def format_label_level(altitude_ft: int) -> str:
    return str(altitude_ft // 100)


def parse_level_input(value: str) -> int:
    level = int(value.strip())
    if level < 0:
        raise ValueError("Flight level/altitude must not be negative")
    return level * 100
