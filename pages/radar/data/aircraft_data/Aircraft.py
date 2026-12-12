import math

from pages.Variables import Variables
from pages.radar.data.aircraft_data.Label import Label
from pages.radar.data.aircraft_data.ConditionalClearance import ConditionalClearance
from pages.radar.helpers.math_helper import get_cos_angle, get_rad_angle, get_sin_angle


class Aircraft:

    # Display values
    body_width = Variables.aircraft_body_width
    body_height = Variables.aircraft_body_height
    history_dots_radius = Variables.aircraft_history_dot_radius
    max_history_dots = Variables.aircraft_history_dot_count

    # LNAV modes
    NAV_HEADING: int = 0
    NAV_ROUTE: int = 1

    def __init__(self):

        # Display values
        self.pos_x = Variables.aircraft_initial_position_x
        self.pos_y = Variables.aircraft_initial_position_y

        # Fixed values
        self.callsign = Variables.aircraft_initial_callsign
        self.type = Variables.aircraft_initial_type
        self.wtc = Variables.aircraft_initial_wake_category

        # Changeable values
        self.heading_req = Variables.aircraft_initial_heading
        self.heading_act = Variables.aircraft_initial_heading
        self.requested_turn_direction = "shortest_right_tie"
        self.squawk = Variables.aircraft_initial_squawk

        self.altitude_req = Variables.aircraft_initial_altitude_ft
        self.altitude_act = Variables.aircraft_initial_altitude_ft

        self.ias_req = Variables.aircraft_initial_ias_knots
        self.ias_act = Variables.aircraft_initial_ias_knots
        self.gs = Variables.aircraft_initial_ias_knots

        self.rate_of_turn_req = Variables.default_turn_rate_dps
        self.rate_of_turn_act = Variables.default_turn_rate_dps

        self.rate_of_climb_req = Variables.aircraft_initial_vertical_speed_fpm
        self.rate_of_climb_act = Variables.aircraft_initial_vertical_speed_fpm
        self.fixed_vertical_speed = False

        self.acceleration_gradient = Variables.aircraft_initial_acceleration_gradient

        self.color_body = Variables.color_aircraft
        self.color_history_dots = Variables.aircraft_history_color
        self.color_prl = Variables.aircraft_prl_color

        self.route = Variables.aircraft_initial_route
        self.nav_mode = Variables.aircraft_initial_nav_mode
        self.nav_waypoints: list[tuple[float, float]] = []
        self.nav_waypoint_names: list[str] = []
        self.nav_route_signature = ""
        self.nav_route_index = 0
        self.reached_waypoints: list[str] = []
        self.conditional_clearances: list[ConditionalClearance] = []
        self.selected = False
        self.bright = False
        self.show_route = False
        self.history_positions: list[tuple[float, float]] = []

        # Draw values
        self.prl_length_in_sec = Variables.default_prl_length_seconds
        initial_prl_data = self.update_prl_data()
        self.prl_end_x = initial_prl_data[0]
        self.prl_end_y = initial_prl_data[1]
        self.label = Label()


    def update_acft(self, elapsed_time_ms: int):
        elapsed_time = elapsed_time_ms / Variables.milliseconds_per_second
        self.reached_waypoints = []
        self.update_speed()
        self.update_level(elapsed_time)
        self.update_heading(elapsed_time)
        self.move(elapsed_time)
        self.add_history_position()
        self.prl_end_x, self.prl_end_y = self.update_prl_data()

    def add_history_position(self):
        self.history_positions.append((self.pos_x, self.pos_y))
        if len(self.history_positions) > self.max_history_dots:
            del self.history_positions[:-self.max_history_dots]

    def update_speed(self):
        # TODO Calc GS
        self.gs = self.ias_act

    def update_level(self, elapsed_time: int | float):
        altitude_difference = self.altitude_req - self.altitude_act
        if altitude_difference == 0:
            self.rate_of_climb_act = 0
            return

        climb_direction = 1 if altitude_difference > 0 else -1
        climb_rate = (
            abs(self.rate_of_climb_req)
            if self.fixed_vertical_speed
            else Variables.default_climb_rate_fpm
        )
        self.rate_of_climb_act = climb_direction * climb_rate
        altitude_change = (
            climb_rate * elapsed_time / Variables.seconds_per_minute
        )

        if abs(altitude_difference) <= altitude_change:
            self.altitude_act = self.altitude_req
            self.rate_of_climb_act = 0
        else:
            self.altitude_act += round(climb_direction * altitude_change)

    def update_heading(self, elapsed_time: int | float):
        self.rate_of_turn_act = max(0, self.rate_of_turn_req)
        desired_heading = self.heading_act if self.nav_mode == "NAV" else self.heading_req
        if self.nav_mode == "NAV" and self.nav_waypoints:
            target_x, target_y = self.nav_waypoints[0]
            distance_to_waypoint = math.hypot(
                target_x - self.pos_x,
                target_y - self.pos_y,
            )
            if distance_to_waypoint <= max(
                Variables.aircraft_waypoint_capture_min_nm,
                self.get_gs_speed_per_sec() * elapsed_time,
            ):
                self.consume_current_waypoint()

        if self.nav_mode == "NAV" and self.nav_waypoints:
            target_x, target_y = self.nav_waypoints[self.nav_route_index]
            delta_x = target_x - self.pos_x
            delta_y = target_y - self.pos_y
            if delta_x != 0 or delta_y != 0:
                desired_heading = math.degrees(math.atan2(delta_x, delta_y)) % 360

        current_heading = self.heading_act % 360
        heading_difference = (desired_heading - current_heading + 180) % 360 - 180
        if self.requested_turn_direction == "right":
            heading_difference = (desired_heading - current_heading) % 360
        elif self.requested_turn_direction == "left":
            heading_difference = -((current_heading - desired_heading) % 360)
        elif heading_difference == -180:
            heading_difference = 180
        max_turn = self.rate_of_turn_act * elapsed_time

        if abs(heading_difference) <= max_turn:
            self.heading_act = desired_heading % 360
        elif heading_difference > 0:
            self.heading_act = (current_heading + max_turn) % 360
        else:
            self.heading_act = (current_heading - max_turn) % 360

    def configure_route(self, points: dict[str, tuple[float, float]]):
        if self.route == self.nav_route_signature:
            return

        self.nav_route_signature = self.route
        self.nav_route_index = 0
        self.nav_waypoint_names = []
        self.nav_waypoints = []
        for waypoint in self.route.split():
            name = waypoint.upper()
            if name in points:
                self.nav_waypoint_names.append(waypoint)
                self.nav_waypoints.append(points[name])

    def consume_current_waypoint(self):
        if not self.nav_waypoint_names:
            return

        self.reached_waypoints.append(self.nav_waypoint_names[0].upper())
        self.nav_waypoint_names.pop(0)
        self.nav_waypoints.pop(0)
        self.route = " ".join(self.nav_waypoint_names)
        self.nav_route_signature = self.route
        self.nav_route_index = 0

    def check_conditional_clearances(
        self,
        previous_altitude: int,
        current_time_seconds: float,
    ):
        from pages.radar.helpers.command_helper import apply_commands

        for clearance in self.conditional_clearances:
            if clearance.fired:
                continue
            triggered = False
            if clearance.trigger_type == "route":
                triggered = str(clearance.trigger_value).upper() in self.reached_waypoints
            elif clearance.trigger_type == "level":
                target_altitude = int(clearance.trigger_value)
                triggered = (
                    min(previous_altitude, self.altitude_act)
                    <= target_altitude
                    <= max(previous_altitude, self.altitude_act)
                )
            elif clearance.trigger_type == "time":
                triggered = current_time_seconds >= float(clearance.trigger_value)

            if triggered:
                apply_commands(self, clearance.commands)
                clearance.fired = True

    def move(self, elapsed_time: int | float):
        next_x, next_y = self.next_pos(elapsed_time)
        self.pos_x = next_x
        self.pos_y = next_y

    def next_pos(self, amount_of_sec):

        r_angle = get_rad_angle(self.heading_act)

        next_x = (
            self.pos_x
            + get_cos_angle(r_angle)
            * self.get_gs_speed_per_sec()
            * amount_of_sec
        )

        next_y = (
            self.pos_y
            + get_sin_angle(r_angle)
            * self.get_gs_speed_per_sec()
            * amount_of_sec
        )

        return next_x, next_y

    def update_prl_data(self):
        return self.next_pos(self.prl_length_in_sec)

    def get_gs_speed_per_sec(self) -> float:
        return self.gs / Variables.seconds_per_hour

    def set_prl_length(self, duration_in_sec: int):
        self.prl_length_in_sec = duration_in_sec
        self.prl_end_x, self.prl_end_y = self.update_prl_data()
