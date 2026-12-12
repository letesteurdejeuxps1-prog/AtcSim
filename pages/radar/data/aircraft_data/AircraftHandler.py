from pages.radar.data.aircraft_data.Aircraft import Aircraft


class AircraftHandler:
    def __init__(self):
        self.mode_a: bool = False
        self.mode_s: bool = True
        self.mode_v: bool = False
        self.trails_enabled = True
        self.aircraft_list: list[Aircraft] = []
        self.navigation_points: dict[str, tuple[float, float]] = {}
        self.aerodromes: list[dict] = []

    def update(self, radar_elapsed_time, simulation_time_seconds: float = 0):
        if radar_elapsed_time is None:
            return

        for aircraft in self.aircraft_list:
            previous_altitude = aircraft.altitude_act
            aircraft.configure_route(self.navigation_points)
            aircraft.update_acft(radar_elapsed_time)
            aircraft.check_conditional_clearances(
                previous_altitude,
                simulation_time_seconds,
            )

    def advance_command_queues(self, elapsed_time: float):
        for aircraft in self.aircraft_list:
            aircraft.advance_command_queue(elapsed_time)

    def set_navigation_points(self, points: dict[str, tuple[float, float]]):
        self.navigation_points = points
        for aircraft in self.aircraft_list:
            aircraft.nav_route_signature = ""
            aircraft.configure_route(points)

    def set_aerodromes(self, aerodromes: list[dict]):
        self.aerodromes = aerodromes
        for aircraft in self.aircraft_list:
            aircraft.set_aerodromes(aerodromes)

    def set_prl_length(self, duration_in_sec: int):
        for aircraft in self.aircraft_list:
            aircraft.prl_length_in_sec = duration_in_sec
            aircraft.prl_end_x, aircraft.prl_end_y = aircraft.update_prl_data()

    def mode_to_switch(self, mode_to_switch):
        if mode_to_switch == 'A':
            self.mode_a = not self.mode_a
        if mode_to_switch == 'S':
            self.mode_s = not self.mode_s
        if mode_to_switch == 'V':
            self.mode_v = not self.mode_v

    def get_label_info(self):
        return self.mode_a, self.mode_s, self.mode_v

    def testing_populate_list(self, list_of_acft: list[Aircraft]):
        self.aircraft_list = list_of_acft
        for aircraft in self.aircraft_list:
            aircraft.set_aerodromes(self.aerodromes)