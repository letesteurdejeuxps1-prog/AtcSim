from dataclasses import dataclass


@dataclass
class ConditionalClearance:
    trigger_type: str
    trigger_value: str | int
    trigger_display: str
    commands: list[tuple[str, str, int | None]]
    command_display: str
    fired: bool = False
