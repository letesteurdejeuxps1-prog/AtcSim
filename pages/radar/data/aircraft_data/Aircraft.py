import math
import random

from pages.Variables import Variables
from pages.radar.data.aircraft_data.Label import Label
from pages.radar.data.aircraft_data.ConditionalClearance import ConditionalClearance
from pages.radar.helpers.runway_helper import get_localizer_geometry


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
        self.aerodromes: list[dict] = []
        self.approach_runway: dict | None = None
        self.approach_end: int | None = None
        self.reached_waypoints: list[str] = []
        self.conditional_clearances: list[ConditionalClearance] = []
        self.selected = False
        self.bright = False
        self.show_route = False
        self.history_positions: list[tuple[float, float]] = []
        self.pending_commands: list[
            tuple[float, tuple[str, str, int | None]]
        ] = []

        # Draw values
        self.prl_length_in_sec = Variables.default_prl_length_seconds
        initial_prl_data = self.update_prl_data()
        self.prl_end_x = initial_prl_data[0]
        self.prl_end_y = initial_prl_data[1]
        self.label = Label()


    def update_acft(self, elapsed_time_ms: int):
        elapsed_time = elapsed_time_ms / Variables.milliseconds_per_second
        self.reached_waypoints = []
        self.update_level(elapsed_time)
        self.update_speed(elapsed_time)
        self.update_heading(elapsed_time)
        self.move(elapsed_time)
        self.add_history_position()
        self.prl_end_x, self.prl_end_y = self.update_prl_data()

    def add_history_position(self):
        self.history_positions.append((self.pos_x, self.pos_y))
        if len(self.history_positions) > self.max_history_dots:
            del self.history_positions[:-self.max_history_dots]

    def queue_commands(self, commands: list[tuple[str, str, int | None]]):
        for command in commands:
            delay = random.uniform(
                Variables.pilot_command_delay_min_seconds,
                Variables.pilot_command_delay_max_seconds,
            )
            self.pending_commands.append((delay, command))

    def advance_command_queue(self, elapsed_time: float):
        from pages.radar.helpers.command_helper import apply_commands

        remaining_time = max(0.0, elapsed_time)
        while self.pending_commands:
            delay, command = self.pending_commands[0]
            unelapsed_delay = delay - remaining_time
            if unelapsed_delay > 1e-9:
                self.pending_commands[0] = (delay - remaining_time, command)
                return

            remaining_time = max(0.0, remaining_time - delay)
            self.pending_commands.pop(0)
            apply_commands(self, [command])

    def update_speed(self, elapsed_time: int | float):
        requested_speed = max(0.0, float(self.ias_req))
        speed_difference = requested_speed - self.ias_act
        max_speed_change = (
            Variables.aircraft_speed_change_rate_knots_per_second
            * elapsed_time
        )
        if abs(speed_difference) <= max_speed_change:
            self.ias_act = requested_speed
        elif speed_difference > 0:
            self.ias_act += max_speed_change
        else:
            self.ias_act -= max_speed_change
        self.gs = self.get_ground_speed_knots()

    def get_true_airspeed_knots(self) -> float:
        altitude_m = max(0.0, self.altitude_act) * Variables.feet_to_meters
        sea_level_temperature = Variables.isa_sea_level_temperature_kelvin
        lapse_rate = Variables.isa_troposphere_lapse_rate_kelvin_per_meter
        tropopause_altitude = Variables.isa_troposphere_top_meters
        tropopause_temperature = Variables.isa_troposphere_top_temperature_kelvin

        if altitude_m <= tropopause_altitude:
            temperature_ratio = (
                1 - lapse_rate * altitude_m / sea_level_temperature
            )
            density_ratio = (
                temperature_ratio
                ** Variables.isa_troposphere_pressure_ratio_exponent
            )
        else:
            tropopause_temperature_ratio = (
                tropopause_temperature / sea_level_temperature
            )
            pressure_ratio_at_tropopause = (
                tropopause_temperature_ratio
                ** Variables.isa_troposphere_temperature_ratio_exponent
            )
            pressure_ratio = pressure_ratio_at_tropopause * math.exp(
                -Variables.isa_gravity_meters_per_second_squared
                * (altitude_m - tropopause_altitude)
                / (
                    Variables.isa_air_gas_constant_joules_per_kg_kelvin
                    * tropopause_temperature
                )
            )
            density_ratio = pressure_ratio / tropopause_temperature_ratio

        density_ratio = max(density_ratio, Variables.air_density_ratio_minimum)
        return max(0.0, self.ias_act) / math.sqrt(density_ratio)

    def get_wind_velocity_knots(self) -> tuple[float, float]:
        wind_toward = math.radians(
            (Variables.wind_direction_from_degrees + 180) % 360
        )
        return (
            Variables.wind_speed_knots * math.sin(wind_toward),
            Variables.wind_speed_knots * math.cos(wind_toward),
        )

    def get_ground_velocity_knots(
        self,
        heading: float | None = None,
    ) -> tuple[float, float]:
        heading_radians = math.radians(
            self.heading_act if heading is None else heading
        )
        true_airspeed = self.get_true_airspeed_knots()
        wind_east, wind_north = self.get_wind_velocity_knots()
        return (
            true_airspeed * math.sin(heading_radians) + wind_east,
            true_airspeed * math.cos(heading_radians) + wind_north,
        )

    def get_ground_speed_knots(self) -> float:
        return math.hypot(*self.get_ground_velocity_knots())

    def get_wind_corrected_heading(self, desired_track: float) -> float:
        true_airspeed = self.get_true_airspeed_knots()
        if true_airspeed <= 0:
            return desired_track % 360

        track_radians = math.radians(desired_track)
        wind_east, wind_north = self.get_wind_velocity_knots()
        crosswind = (
            wind_east * math.cos(track_radians)
            - wind_north * math.sin(track_radians)
        )
        correction = math.degrees(
            math.asin(
                max(-1.0, min(1.0, -crosswind / true_airspeed))
            )
        )
        return (desired_track + correction) % 360

    def set_aerodromes(self, aerodromes: list[dict]):
        self.aerodromes = aerodromes

    def get_nearest_active_runway(self) -> tuple[dict, int] | None:
        nearest_runway = None
        nearest_distance = math.inf
        for aerodrome in self.aerodromes:
            for runway in aerodrome["runways"]:
                runway_end = runway.get("active_end", 1)
                threshold = runway[f"threshold_{runway_end}_converted"]
                distance = math.dist((self.pos_x, self.pos_y), threshold)
                if distance < nearest_distance:
                    nearest_distance = distance
                    nearest_runway = runway, runway_end
        return nearest_runway

    def has_active_approach_runway(self) -> bool:
        return self.get_nearest_active_runway() is not None

    def clear_for_approach(self) -> bool:
        active_runway = self.get_nearest_active_runway()
        if active_runway is None:
            return False

        self.approach_runway, self.approach_end = active_runway
        self.nav_mode = "APP"
        self.requested_turn_direction = "shortest_right_tie"
        return True

    def cancel_approach(self):
        self.approach_runway = None
        self.approach_end = None

    def get_approach_track(self) -> float | None:
        if self.approach_runway is None or self.approach_end is None:
            return None

        threshold, outbound = get_localizer_geometry(
            self.approach_runway,
            self.approach_end,
        )
        relative_x = self.pos_x - threshold[0]
        relative_y = self.pos_y - threshold[1]
        along_localizer = relative_x * outbound[0] + relative_y * outbound[1]
        inbound_heading = math.degrees(
            math.atan2(-outbound[0], -outbound[1])
        ) % 360
        if along_localizer <= 0:
            return inbound_heading

        target_along = max(
            0.0,
            along_localizer - Variables.approach_intercept_lookahead_nm,
        )
        target_x = threshold[0] + outbound[0] * target_along
        target_y = threshold[1] + outbound[1] * target_along
        delta_x = target_x - self.pos_x
        delta_y = target_y - self.pos_y
        if delta_x == 0 and delta_y == 0:
            return inbound_heading
        return math.degrees(math.atan2(delta_x, delta_y)) % 360

    def update_level(self, elapsed_time: int | float):
        altitude_difference = self.altitude_req - self.altitude_act
        if altitude_difference == 0:
            self.rate_of_climb_act = 0
            return

        climb_direction = 1 if altitude_difference > 0 else -1
        requested_rate = (
            abs(self.rate_of_climb_req)
            if self.fixed_vertical_speed
            else Variables.default_climb_rate_fpm
        )
        elapsed_time = max(0.0, elapsed_time)
        current_rate_toward_level = self.rate_of_climb_act * climb_direction
        distance_to_level = abs(altitude_difference)
        estimated_distance_this_step = (
            max(0.0, current_rate_toward_level)
            * elapsed_time
            / Variables.seconds_per_minute
        )
        distance_after_step = max(
            0.0,
            distance_to_level - estimated_distance_this_step,
        )
        braking_rate_limit = math.sqrt(
            2
            * Variables.aircraft_climb_deceleration_fpm_per_second
            * Variables.seconds_per_minute
            * distance_after_step
        )
        target_rate_toward_level = min(requested_rate, braking_rate_limit)
        target_rate = target_rate_toward_level * climb_direction

        rate_difference = target_rate - self.rate_of_climb_act
        rate_change_per_second = (
            Variables.aircraft_climb_deceleration_fpm_per_second
            if self.rate_of_climb_act * rate_difference < 0
            else Variables.aircraft_climb_acceleration_fpm_per_second
        )
        max_rate_change = rate_change_per_second * elapsed_time
        rate_change = max(
            -max_rate_change,
            min(rate_difference, max_rate_change),
        )
        next_rate = self.rate_of_climb_act + rate_change
        average_rate_toward_level = (
            self.rate_of_climb_act + next_rate
        ) * climb_direction / 2
        altitude_change = (
            average_rate_toward_level
            * elapsed_time
            / Variables.seconds_per_minute
        )

        if altitude_change >= distance_to_level:
            self.altitude_act = self.altitude_req
            self.rate_of_climb_act = 0
        else:
            self.altitude_act += climb_direction * altitude_change
            self.rate_of_climb_act = next_rate

    def update_heading(self, elapsed_time: int | float):
        self.rate_of_turn_act = max(0, self.rate_of_turn_req)
        desired_heading = (
            self.heading_act
            if self.nav_mode == "NAV"
            or (self.nav_mode == "APP" and self.approach_runway is not None)
            else self.heading_req
        )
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
                desired_track = math.degrees(math.atan2(delta_x, delta_y)) % 360
                desired_heading = self.get_wind_corrected_heading(desired_track)
        elif self.nav_mode == "APP" and self.approach_runway is not None:
            desired_track = self.get_approach_track()
            if desired_track is not None:
                desired_heading = self.get_wind_corrected_heading(desired_track)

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
                self.queue_commands(clearance.commands)
                clearance.fired = True

    def move(self, elapsed_time: int | float):
        self.gs = self.get_ground_speed_knots()
        next_x, next_y = self.next_pos(elapsed_time)
        self.pos_x = next_x
        self.pos_y = next_y

    def next_pos(self, amount_of_sec):
        ground_velocity_east, ground_velocity_north = self.get_ground_velocity_knots()
        distance_nm = amount_of_sec / Variables.seconds_per_hour
        next_x = (
            self.pos_x
            + ground_velocity_east * distance_nm
        )

        next_y = (
            self.pos_y
            + ground_velocity_north * distance_nm
        )

        return next_x, next_y

    def update_prl_data(self):
        return self.next_pos(self.prl_length_in_sec)

    def get_gs_speed_per_sec(self) -> float:
        return self.gs / Variables.seconds_per_hour

    def set_prl_length(self, duration_in_sec: int):
        self.prl_length_in_sec = duration_in_sec
        self.prl_end_x, self.prl_end_y = self.update_prl_data()
