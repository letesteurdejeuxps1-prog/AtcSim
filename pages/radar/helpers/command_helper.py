from pages.radar.data.aircraft_data.Aircraft import Aircraft
from pages.radar.helpers.level_helper import parse_level_input
from pages.Variables import Variables


def apply_commands(
    aircraft: Aircraft,
    commands: list[tuple[str, str, int | None]],
):
    for command, value, extra in commands:
        if command in ("right", "left", "heading"):
            aircraft.heading_req = int(value)
            aircraft.nav_mode = "HDG"
            aircraft.cancel_approach()
            aircraft.requested_turn_direction = {
                "right": "right",
                "left": "left",
                "heading": "shortest_right_tie",
            }[command]
            if extra is not None:
                aircraft.rate_of_turn_req = extra / 60
        elif command in ("altitude", "descend"):
            aircraft.altitude_req = parse_level_input(value)
            if extra is not None:
                aircraft.rate_of_climb_req = extra * 100
                aircraft.fixed_vertical_speed = True
        elif command == "speed":
            aircraft.ias_req = int(value)
        elif command == "direct":
            aircraft.cancel_approach()
            route = aircraft.route.split()
            point = value.upper()
            route_index = next(
                (index for index, name in enumerate(route) if name.upper() == point),
                None,
            )
            aircraft.route = " ".join(
                route[route_index:] if route_index is not None else [point]
            )
            aircraft.nav_route_signature = ""
            aircraft.nav_mode = "NAV"
        elif command == "approach":
            if not aircraft.clear_for_approach():
                raise ValueError(Variables.command_no_active_runway_error)
