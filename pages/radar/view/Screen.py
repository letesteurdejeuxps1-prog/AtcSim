import pygame

from pages.Variables import Variables
from pages.radar.data.aircraft_data.AircraftHandler import AircraftHandler
from pages.radar.data.Airspace import Airspace
from pages.radar.view.Camera import Camera
from pages.radar.view.Drawer import Drawer
from pages.radar.view.menus.GenericWindow import GenericWindow
from pages.radar.view.menus.MainMenu import MainMenu


class Screen:

    radar_color_bg: tuple[int, int, int] = Variables.color_radar_background

    def __init__(self, surface: pygame.Surface, root_directory: str, camera: Camera, variables: Variables, main_menu: MainMenu):
        self.radar_show_navaids_name = Variables.radar_show_navaid_names
        self.surface = surface
        self.variables = variables
        self.root_directory = root_directory
        self.camera = camera
        self.zoom = Variables.default_airspace_zoom
        self.drawer = Drawer(self.surface, self.root_directory, self.camera)
        self.main_menu = main_menu
        self.windows = []
        self.qdm_tool = None
        self.cam_offset_x = 0
        self.cam_offset_y = 0

    def update(self, asp: Airspace, acft_handler: AircraftHandler):
        self.draw_airspace(asp)
        self.draw_aerodromes(asp)
        self.draw_acft(acft_handler)
        self.draw_qdm()
        self.draw_menus()
        self.draw_windows()

    def fill_bg(self):
        self.surface.fill(self.radar_color_bg)

    def resize(self, surface: pygame.Surface, width: int):
        self.surface = surface
        self.drawer.surface = surface
        self.main_menu.resize(width)

    def draw_airspace(self, asp: Airspace):
        for area in asp.areas:
            self.drawer.draw_area(area)
        
        for point in asp.points:
            self.drawer.draw_icon_radar(
                point,
                Variables.radar_show_point_names,
            )

    def draw_aerodromes(self, airspace: Airspace):
        for aerodrome in airspace.aerodromes:
            self.drawer.draw_area(aerodrome["ctr"])
            self.drawer.draw_aerodrome(aerodrome)

    def draw_acft(self, acft_handler: AircraftHandler):
        mode_to_display_in_label = acft_handler.get_label_info()
        for acft in acft_handler.aircraft_list:
            acft.label.set_modes_to_display_in_label(mode_to_display_in_label)
            self.drawer.draw_acft(acft, acft_handler.trails_enabled)

    def draw_qdm(self):
        if self.qdm_tool is not None:
            self.qdm_tool.update_preview(self.get_mouse_world_position())
            self.qdm_tool.draw(self.surface, self.camera, self.drawer.font)

    def get_mouse_world_position(self) -> tuple[float, float]:
        mouse_x, mouse_y = pygame.mouse.get_pos()
        return (
            (mouse_x + self.camera.cam_offset_x) / self.camera.zoom,
            -(mouse_y + self.camera.cam_offset_y) / self.camera.zoom,
        )

    def draw_menus(self):
        self.draw_main_menu()

    def draw_main_menu(self):
        self.drawer.draw_main_menu(self.main_menu)

    def add_window(self, window: GenericWindow):
        self.windows.append(window)

    def draw_windows(self):
        for window in self.windows:
            window.draw(
                self.surface,
                self.drawer.font
            )
