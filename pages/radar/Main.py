import os
import pathlib
import pygame

from pages.Variables import Variables
from pages.radar.EventHandler import EventHandler
from pages.radar.data.aircraft_data.AircraftHandler import AircraftHandler
from pages.radar.data.Airspace import Airspace
from pages.radar.helpers.Test import Test
from pages.radar.helpers.command_helper import apply_commands
from pages.radar.view.Camera import Camera
from pages.radar.view.QDM import QDMTool
from pages.radar.view.Screen import Screen
from pages.radar.view.menus.AircraftWindow import AircraftWindow
from pages.radar.view.menus.AerodromeWindow import AerodromeWindow
from pages.radar.view.menus.BrightWindow import BrightWindow
from pages.radar.view.menus.CommandWindow import CommandWindow
from pages.radar.view.menus.ConditionalClearanceWindow import ConditionalClearanceWindow
from pages.radar.view.menus.InfoWindow import InfoWindow
from pages.radar.view.menus.MeteoWindow import MeteoWindow
from pages.radar.view.menus.MainMenu import MainMenu


class Main:

    def __init__(self, v: Variables, working_dir: str) -> None:
        # Passed Variables
        self.variables = v
        self.root_directory = working_dir

        # Set up internal vars
        self.is_running = True
        self.path_root = str(pathlib.Path(working_dir).resolve())
        # General variables
        self.path_airspace_file: str = Variables.default_airspace_file
        self.path_airspace_folder: str = Variables.airspace_folder
        self.radar_refresh_rate_ticker = 0

        # click variables
        self.left_click_on = False
        self.right_click_on = False
        self.middle_click_on = False

        # Init PyGame and other stuff
        pygame.init()
        pygame.mixer.init()
        self.font = pygame.font.SysFont(
            Variables.font_family,
            Variables.font_size,
        )
        info = pygame.display.Info()
        self.desktop_size = (info.current_w, info.current_h)
        self.windowed_size = (
            min(Variables.initial_window_width, info.current_w),
            min(Variables.initial_window_height, info.current_h),
        )
        self.minimum_window_size = (
            Variables.minimum_window_width,
            Variables.minimum_window_height,
        )
        self.is_windowed_fullscreen = False
        self.variables.display_width, self.variables.display_height = self.windowed_size
        self.main_surface = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
        self.main_clock: pygame.time.Clock = pygame.time.Clock()

        # Init objects
        self.event_handler = EventHandler(self)
        self.airspace = Airspace()
        self.aircraft_handler = AircraftHandler()
        self.camera = Camera()
        self.qdm_tool = QDMTool()
        self.simulation_time_seconds = (
            Variables.initial_simulation_hour * Variables.seconds_per_hour
            + Variables.initial_simulation_minute * Variables.seconds_per_minute
            + Variables.initial_simulation_second
        )
        self.aircraft_window = AircraftWindow(*Variables.aircraft_window_geometry)
        self.aerodrome_window = AerodromeWindow(*Variables.aerodrome_window_geometry)
        self.meteo_window = MeteoWindow(*Variables.meteo_window_geometry[:2])
        self.command_window = CommandWindow(
            *Variables.command_window_geometry[:2],
            *Variables.command_window_geometry[2:],
            lambda: self.aircraft_window.aircraft,
            set(),
            lambda: self.simulation_time_seconds,
        )
        self.bright_window = BrightWindow(*Variables.bright_window_geometry)
        self.info_window = InfoWindow(*Variables.info_window_geometry[:2])
        self.conditional_window = ConditionalClearanceWindow(
            *Variables.conditional_window_geometry[:2],
            lambda: self.aircraft_window.aircraft,
        )
        # TODO Remove next line after debug
        self.testing_object = Test()
        self.main_menu = MainMenu(
            self.variables.display_width,
            self.aircraft_handler.set_prl_length,
            self.aircraft_handler.mode_to_switch,
            self.toggle_trails,
            self.open_aircraft_window,
            self.open_aerodrome_window,
            self.open_meteo_window,
            self.open_command_window,
            self.open_bright_window,
            self.qdm_tool.set_button_selected,
            self.open_info_window,
            self.open_conditional_window,
        )
        self.aircraft_window.visibility_changed_callback = (
            lambda visible: self.main_menu.set_window_button_selected("Aircraft", visible)
        )
        self.aerodrome_window.visibility_changed_callback = (
            lambda visible: self.main_menu.set_window_button_selected("AD", visible)
        )
        self.command_window.visibility_changed_callback = (
            lambda visible: self.main_menu.set_window_button_selected("CMD", visible)
        )
        self.bright_window.visibility_changed_callback = (
            lambda visible: self.main_menu.set_window_button_selected("BRIGHT", visible)
        )
        self.info_window.visibility_changed_callback = (
            lambda visible: self.main_menu.set_window_button_selected("INFO", visible)
        )
        self.conditional_window.visibility_changed_callback = (
            lambda visible: self.main_menu.set_window_button_selected("COND", visible)
        )
        self.screen = Screen(self.main_surface, self.root_directory, self.camera, self.variables, self.main_menu)
        self.screen.add_window(self.aircraft_window)
        self.screen.add_window(self.aerodrome_window)
        self.screen.add_window(self.meteo_window)
        self.screen.add_window(self.command_window)
        self.screen.add_window(self.bright_window)
        self.screen.add_window(self.info_window)
        self.screen.add_window(self.conditional_window)
        self.screen.qdm_tool = self.qdm_tool
        self.screen.drawer.clock_seconds = self.simulation_time_seconds

        # Init function
        self.init()

    def test_init(self):
        # TODO: REMOVE FUNCTION AFTER DEBUG
        acfts = self.testing_object.load_acft(self.root_directory, self.airspace.origin_lon, self.airspace.origin_lat)
        self.aircraft_handler.testing_populate_list(acfts)

    def toggle_trails(self):
        self.aircraft_handler.trails_enabled = not self.aircraft_handler.trails_enabled

    def open_aircraft_window(self, visible: bool = True):
        if visible:
            self.aircraft_window.open()
        else:
            self.aircraft_window.close()

    def open_meteo_window(self, args=None):
        self.meteo_window.open()

    def open_aerodrome_window(self, visible: bool = True):
        if visible:
            self.aerodrome_window.open()
        else:
            self.aerodrome_window.close()

    def open_command_window(self, visible: bool = True):
        if visible:
            self.command_window.open()
        else:
            self.command_window.close()

    def open_bright_window(self, visible: bool = True):
        if visible:
            self.bright_window.place_away_from(
                self.screen.windows,
                (self.variables.display_width, self.variables.display_height),
            )
            self.bright_window.open()
        else:
            self.bright_window.close()

    def open_info_window(self, visible: bool = True):
        if visible:
            self.info_window.open()
        else:
            self.info_window.close()

    def open_conditional_window(self, visible: bool = True):
        if visible:
            self.conditional_window.open()
        else:
            self.conditional_window.close()

    def init(self):
        pygame.display.set_caption(self.variables.game_caption)
        self.variables.display_width_half = self.variables.display_width // 2
        self.variables.display_height_half = self.variables.display_height // 2
        self.load_airspace()
        self.aerodrome_window.set_aerodromes(self.airspace.aerodromes)
        self.camera.set_center(
            self.variables.display_width,
            self.variables.display_height
        )
        # TODO: REMOVE NEXT LINE AFTER DEBUG
        self.test_init()
        self.aircraft_handler.set_aerodromes(self.airspace.aerodromes)
        navigation_points = {}
        for point in self.airspace.points:
            navigation_points[point.name.upper()] = (point.pos_x, point.pos_y)
            if point.abbreviation:
                navigation_points[point.abbreviation.upper()] = (point.pos_x, point.pos_y)
        self.aircraft_handler.set_navigation_points(navigation_points)
        self.aircraft_window.set_navigation_points(set(navigation_points))
        self.command_window.set_navigation_points(set(navigation_points))

    def resize_window(self, width: int, height: int, flags: int = pygame.RESIZABLE):
        if flags != pygame.NOFRAME:
            width = max(self.minimum_window_size[0], width)
            height = max(self.minimum_window_size[1], height)
        old_width = self.variables.display_width
        old_height = self.variables.display_height
        self.main_surface = pygame.display.set_mode((width, height), flags)
        self.variables.display_width = width
        self.variables.display_height = height
        self.variables.display_width_half = width // 2
        self.variables.display_height_half = height // 2
        self.camera.cam_offset_x -= (width - old_width) / 2
        self.camera.cam_offset_y -= (height - old_height) / 2
        self.screen.resize(self.main_surface, width)

    def toggle_windowed_fullscreen(self):
        if self.is_windowed_fullscreen:
            self.is_windowed_fullscreen = False
            self.resize_window(*self.windowed_size, flags=pygame.RESIZABLE)
        else:
            self.windowed_size = pygame.display.get_window_size()
            self.is_windowed_fullscreen = True
            self.resize_window(*self.desktop_size, flags=pygame.NOFRAME)

    def run(self):
        while self.is_running:
            self.screen.fill_bg()
            for event in pygame.event.get():
                self.event_handler.handle_event(event)

            radar_elapsed_time = self.get_radar_update_elapsed_time()
            self.aircraft_handler.update(
                radar_elapsed_time,
                self.simulation_time_seconds,
            )
            for aircraft in self.aircraft_handler.aircraft_list:
                aircraft.bright = self.bright_window.is_aircraft_bright(aircraft)

            self.screen.update(
                self.airspace,
                self.aircraft_handler
            )
            pygame.display.flip()

            elapsed_frame_ms = self.main_clock.tick(self.variables.display_fps)
            self.simulation_time_seconds += (
                elapsed_frame_ms / Variables.milliseconds_per_second
            )
            self.aircraft_handler.advance_command_queues(
                elapsed_frame_ms / Variables.milliseconds_per_second
            )
            self.screen.drawer.clock_seconds = self.simulation_time_seconds

        pygame.quit()

    def load_airspace(self):
        airspace_file_path = os.path.join(
            self.path_root,
            self.path_airspace_folder,
            self.path_airspace_file
        )
        self.airspace.load(airspace_file_path)

    def get_radar_update_elapsed_time(self):
        self.radar_refresh_rate_ticker += self.main_clock.get_time()
        if self.radar_refresh_rate_ticker >= self.variables.radar_refresh_rate_in_ms:
            elapsed_time = self.radar_refresh_rate_ticker
            self.radar_refresh_rate_ticker = self.radar_refresh_rate_ticker - self.variables.radar_refresh_rate_in_ms
            return elapsed_time
        else:
            return None
