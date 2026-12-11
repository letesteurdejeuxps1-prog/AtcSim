import math
import os

import pygame

from pages.radar.data.aircraft_data.Aircraft import Aircraft
from pages.radar.data.airspace_data.Point import Point
from pages.radar.helpers.conversion_helper import world_to_screen_x, world_to_screen_y
from pages.radar.helpers.level_helper import TRANSITION_LEVEL_FL
from pages.radar.view.Camera import Camera
from pages.radar.view.menus.GenericButton import GenericButton
from pages.radar.view.menus.MainMenu import MainMenu


class Drawer:
    icon_file_folder = os.path.join("pages", "radar", "medias")
    icon_file_format = ".png"
    point_color: str = "W"
    color_default: tuple[int, int, int] = (200, 200, 200)
    color_bright: tuple[int, int, int] = (45, 250, 250)

    font_size: int = 14

    label_offset_y = 2

    def __init__(self, surface: pygame.Surface, root_directory: str, camera: Camera):
        self.surface = surface
        self.root_directory = root_directory
        self.camera = camera
        self.font = pygame.font.SysFont("consolas", self.font_size)
        self.clock_seconds = 9 * 60 * 60

    def draw_line_radar(
            self,
            start_x: int | float,
            start_y: int | float,
            end_x: int | float,
            end_y: int | float,
            color: tuple[int, int, int],
            width: int = 2
    ):
        sx = int(world_to_screen_x(start_x, self.camera.cam_offset_x, self.camera.zoom))
        sy = int(world_to_screen_y(start_y, self.camera.cam_offset_y, self.camera.zoom))
        ex = int(world_to_screen_x(end_x, self.camera.cam_offset_x, self.camera.zoom))
        ey = int(world_to_screen_y(end_y, self.camera.cam_offset_y, self.camera.zoom))

        pygame.draw.line(
            self.surface,
            color,
            (sx, sy),
            (ex, ey),
            width
        )

    def draw_line_screen(
            self,
            start_x: int,
            start_y: int,
            end_x: int,
            end_y: int,
            color: tuple[int, int, int],
            width: int = 1
    ):
        pygame.draw.line(
            self.surface,
            color,
            (start_x, start_y),
            (end_x, end_y),
            width
        )

    def draw_rect_centered_radar(
            self,
            pos_x: int | float,
            pos_y: int | float,
            width: int | float,
            height: int | float,
            color: tuple[int, int, int],
            border: int = 1
    ):
        start_x = int(world_to_screen_x(pos_x, self.camera.cam_offset_x, self.camera.zoom))
        start_y = int(world_to_screen_y(pos_y, self.camera.cam_offset_y, self.camera.zoom))

        rect = pygame.Rect(0, 0, width, height)
        rect.center = start_x, start_y
        pygame.draw.rect(
            self.surface,
            color,
            rect,
            border
        )

    def draw_fixed_rect_from_rect_radar(
            self,
            rect: pygame.Rect,
            color: tuple[int, int, int],
            border_width = 0
    ):
        pygame.draw.rect(
            self.surface,
            color,
            rect,
            border_width
        )

    def draw_area(self, area):
        color = {
            "restricted": (255, 60, 60),
            "ctr": (100, 180, 255),
        }.get(area.category, (155, 155, 155))

        if area.type == "circle" and area.center_converted is not None:
            center = self.world_to_screen(area.center_converted)
            radius = max(1, round(area.radius * self.camera.zoom))
            pygame.draw.circle(
                self.surface,
                color,
                center,
                radius,
                2,
            )
            self.draw_area_label(area, center, color)
            return

        coordinates = area.coordinates_converted
        if len(coordinates) < 2:
            return
        screen_coordinates = [self.world_to_screen(point) for point in coordinates]
        pygame.draw.lines(self.surface, color, True, screen_coordinates, 2)
        if area.category == "restricted":
            center = (
                round(sum(point[0] for point in screen_coordinates) / len(screen_coordinates)),
                round(sum(point[1] for point in screen_coordinates) / len(screen_coordinates)),
            )
            self.draw_area_label(area, center, color)

    def world_to_screen(self, position: tuple[float, float]) -> tuple[int, int]:
        return (
            round(world_to_screen_x(position[0], self.camera.cam_offset_x, self.camera.zoom)),
            round(world_to_screen_y(position[1], self.camera.cam_offset_y, self.camera.zoom)),
        )

    def draw_area_label(self, area, center: tuple[int, int], color):
        if area.limit_high is None and area.limit_low is None:
            return

        upper = self.format_airspace_level(area.limit_high)
        lower = self.format_airspace_level(area.limit_low)
        upper_surface = self.font.render(upper, True, color) if upper else None
        lower_surface = self.font.render(lower, True, color) if lower else None
        text_width = max(
            upper_surface.get_width() if upper_surface else 0,
            lower_surface.get_width() if lower_surface else 0,
        )
        line_width = max(28, text_width + 8)
        left, right = center[0] - line_width // 2, center[0] + line_width // 2
        top = center[1] - (self.font_size + 5)
        bottom = center[1] + self.font_size + 5
        pygame.draw.line(self.surface, color, (left, top), (right, top), 2)
        pygame.draw.line(self.surface, color, (left, bottom), (right, bottom), 2)
        if upper_surface:
            self.surface.blit(upper_surface, upper_surface.get_rect(center=(center[0], center[1] - 8)))
        if lower_surface:
            self.surface.blit(lower_surface, lower_surface.get_rect(center=(center[0], center[1] + 8)))

    @staticmethod
    def format_airspace_level(altitude: int | None) -> str:
        if altitude is None:
            return ""
        if altitude == 0:
            return "GND"
        if altitude >= TRANSITION_LEVEL_FL * 100:
            return f"FL{altitude // 100:02d}"
        return f"{altitude} ft"

    def draw_aerodrome(self, aerodrome: dict):
        ctr = aerodrome["ctr"]
        if ctr.coordinates_converted:
            center = (
                sum(point[0] for point in ctr.coordinates_converted) / len(ctr.coordinates_converted),
                sum(point[1] for point in ctr.coordinates_converted) / len(ctr.coordinates_converted),
            )
            screen_center = self.world_to_screen(center)
            label = aerodrome["icao"] or aerodrome["name"]
            text = self.font.render(label, True, (100, 180, 255))
            self.surface.blit(text, text.get_rect(center=screen_center))

        for runway in aerodrome["runways"]:
            start = runway["threshold_1_converted"]
            end = runway["threshold_2_converted"]
            self.draw_line_radar(*start, *end, (230, 230, 230), 3)
            for name, threshold in (
                (runway.get("name_1", ""), start),
                (runway.get("name_2", ""), end),
            ):
                if name:
                    screen_position = self.world_to_screen(threshold)
                    text = self.font.render(name, True, (230, 230, 230))
                    self.surface.blit(
                        text,
                        text.get_rect(center=(screen_position[0], screen_position[1] - 10)),
                    )

    def draw_acft(self, acft: Aircraft, show_history: bool = True):
        if show_history:
            for history_x, history_y in acft.history_positions:
                self.draw_filled_circle_radar(
                    history_x,
                    history_y,
                    acft.history_dots_radius,
                    acft.color_history_dots,
                )

        aircraft_color = self.color_bright if acft.bright else acft.color_body
        prl_color = self.color_bright if acft.bright else acft.color_prl

        # Acft body
        self.draw_rect_centered_radar(
            acft.pos_x,
            acft.pos_y,
            acft.body_width,
            acft.body_height,
            aircraft_color
        )

        # Acft PRL
        self.draw_line_radar(
            acft.pos_x,
            acft.pos_y,
            acft.prl_end_x,
            acft.prl_end_y,
            prl_color
        )

        if acft.show_route and acft.nav_waypoints:
            route_points = [(acft.pos_x, acft.pos_y), *acft.nav_waypoints]
            elapsed_route_distance = 0.0
            for start, end in zip(route_points, route_points[1:]):
                self.draw_line_radar(*start, *end, (255, 190, 70), 2)
                elapsed_route_distance += math.dist(start, end)
                eta_seconds = (
                    self.clock_seconds + elapsed_route_distance * 3600 / acft.gs
                    if acft.gs > 0
                    else None
                )
                eta = (
                    self.format_clock_time(eta_seconds)
                    if eta_seconds is not None
                    else "--:--"
                )
                point_x = world_to_screen_x(end[0], self.camera.cam_offset_x, self.camera.zoom)
                point_y = world_to_screen_y(end[1], self.camera.cam_offset_y, self.camera.zoom)
                self.draw_route_eta((round(point_x) + 8, round(point_y) - 8), eta)

        self.draw_aircraft_label(acft)

    @staticmethod
    def format_clock_time(seconds: float) -> str:
        seconds_in_day = 24 * 60 * 60
        time_of_day = int(seconds) % seconds_in_day
        hours, remainder = divmod(time_of_day, 60 * 60)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}"

    def draw_route_eta(self, position: tuple[int, int], eta: str):
        rendered = self.font.render(eta, True, (255, 190, 70))
        rect = rendered.get_rect(topleft=position)
        pygame.draw.rect(self.surface, (0, 0, 0), rect.inflate(4, 2))
        self.surface.blit(rendered, rect)

    def draw_filled_circle_radar(
            self,
            pos_x: int | float,
            pos_y: int | float,
            radius: int,
            color: tuple[int, int, int]
    ):
        screen_x = int(world_to_screen_x(pos_x, self.camera.cam_offset_x, self.camera.zoom))
        screen_y = int(world_to_screen_y(pos_y, self.camera.cam_offset_y, self.camera.zoom))
        pygame.draw.circle(self.surface, color, (screen_x, screen_y), radius)

    def draw_aircraft_label(self, acft: Aircraft):

        label = acft.label

        label.update_layout(
            acft,
            self.camera,
            self.font
        )

        label_background = pygame.Surface(label.rect.size, pygame.SRCALPHA)
        label_background.fill((90, 90, 90, 170))
        self.surface.blit(label_background, label.rect.topleft)
        if acft.selected:
            pygame.draw.rect(self.surface, (255, 220, 100), label.rect, 2)

        # --------------------------------------------------------------
        # Aircraft position
        # --------------------------------------------------------------

        aircraft_x = int(
            world_to_screen_x(
                acft.pos_x,
                self.camera.cam_offset_x,
                self.camera.zoom
            )
        )

        aircraft_y = int(
            world_to_screen_y(
                acft.pos_y,
                self.camera.cam_offset_y,
                self.camera.zoom
            )
        )

        # --------------------------------------------------------------
        # Leader line
        # --------------------------------------------------------------

        connection_x, connection_y = label.get_connection_point(
            acft,
            self.camera
        )

        self.draw_line_screen(
            aircraft_x,
            aircraft_y,
            connection_x,
            connection_y,
            self.color_bright if acft.bright else self.color_default,
            1
        )

        # --------------------------------------------------------------
        # Draw fields
        # --------------------------------------------------------------

        for line in label.lines:

            for field_name, field_value in line:

                rect = label.field_rects[field_name]

                # Hover background
                if label.hovered_field == field_name:
                    pygame.draw.rect(
                        self.surface,
                        label.field_hover_color,
                        rect
                    )

                # Text
                text_surface = self.font.render(
                    str(field_value),
                    True,
                    (255, 70, 70)
                    if field_name == "squawk_status" and field_value != "VFR"
                    else (self.color_bright)
                    if acft.bright
                    else (self.color_default)
                )

                self.surface.blit(
                    text_surface,
                    rect.topleft
                )

    def draw_icon_radar(self, point: Point, should_display_name: bool = False):
        if point.pygame_img is None:
            point.set_image_file(
                self.root_directory,
                self.icon_file_folder,
                self.point_color,
                self.icon_file_format,
            )

        if isinstance(point.pygame_img, pygame.Surface):
            pos_x = int(world_to_screen_x(point.pos_x, self.camera.cam_offset_x, self.camera.zoom))
            pos_y = int(world_to_screen_y(point.pos_y, self.camera.cam_offset_y, self.camera.zoom))
            rect = point.pygame_img.get_rect(center=(pos_x, pos_y))
            self.surface.blit(point.pygame_img, rect)

        if should_display_name:
            txt = point.abbreviation.upper()
            if self.point_color == 'W':
                color = (255, 255, 255)
            elif self.point_color == 'B':
                color = (0, 0, 0)
            else:
                color = self.color_default
            pos_x = int(world_to_screen_x(point.pos_x, self.camera.cam_offset_x, self.camera.zoom))
            pos_y = int(world_to_screen_y(point.pos_y, self.camera.cam_offset_y, self.camera.zoom))
            txt_surface = self.font.render(txt, True, color)
            txt_rect = txt_surface.get_rect()
            txt_rect.centerx = pos_x
            if isinstance(point.pygame_img, pygame.Surface):
                txt_rect.top = pos_y + point.pygame_img.get_height() // 2 + self.label_offset_y

            self.surface.blit(txt_surface, txt_rect)

    def draw_main_menu(self, main_menu: MainMenu):
        # Draw BG
        self.draw_fixed_rect_from_rect_radar(main_menu.rect, main_menu.bg_color)

        # Draw buttons
        for button in main_menu.button_list:
            self.draw_menu_button(button)

        clock_rect = pygame.Rect(main_menu.width - 245, 10, 110, 30)
        pygame.draw.rect(self.surface, (70, 70, 70), clock_rect)
        pygame.draw.rect(self.surface, (255, 255, 255), clock_rect, 2)
        clock_text = self.font.render(
            self.format_clock_time(self.clock_seconds),
            True,
            (255, 255, 255),
        )
        self.surface.blit(clock_text, clock_text.get_rect(center=clock_rect.center))

        transition_rect = pygame.Rect(main_menu.width - 125, 10, 110, 30)
        pygame.draw.rect(self.surface, (70, 70, 70), transition_rect)
        pygame.draw.rect(self.surface, (255, 255, 255), transition_rect, 2)
        transition_text = self.font.render(
            f"TL FL{TRANSITION_LEVEL_FL:03d}",
            True,
            (255, 255, 255),
        )
        self.surface.blit(transition_text, transition_text.get_rect(center=transition_rect.center))

    def draw_menu_button(self, button: GenericButton):
        # Draw BG
        self.draw_fixed_rect_from_rect_radar(button.rect, button.get_bg_color())
        self.draw_fixed_rect_from_rect_radar(button.rect, button.get_margin_color(), 3)

        # Draw text
        text = str(button.txt)
        font_size = self.font_size
        button_font = self.font
        while font_size > 8:
            button_font = pygame.font.SysFont("consolas", font_size)
            if button_font.size(text)[0] <= button.width - 8:
                break
            font_size -= 1
        text_surface = button_font.render(text, True, button.txt_color)
        mid_x = button.rect.centerx
        mid_y = button.rect.centery
        rect = text_surface.get_rect(center=(mid_x, mid_y))
        self.surface.blit(text_surface, rect)
