import math

import pygame

from pages.Variables import Variables
from pages.radar.data.aircraft_data.Aircraft import Aircraft
from pages.radar.data.airspace_data.Point import Point
from pages.radar.helpers.conversion_helper import world_to_screen_x, world_to_screen_y
from pages.radar.helpers.runway_helper import get_localizer_geometry
from pages.radar.view.Camera import Camera
from pages.radar.view.menus.GenericButton import GenericButton
from pages.radar.view.menus.MainMenu import MainMenu


class Drawer:
    icon_file_folder = Variables.radar_icon_folder
    icon_file_format = Variables.radar_icon_extension
    point_color: str = Variables.radar_point_icon_color
    color_default: tuple[int, int, int] = Variables.color_default_text
    color_bright: tuple[int, int, int] = Variables.color_bright

    font_size: int = Variables.font_size

    label_offset_y = Variables.radar_point_label_offset_y

    def __init__(self, surface: pygame.Surface, root_directory: str, camera: Camera):
        self.surface = surface
        self.root_directory = root_directory
        self.camera = camera
        self.font = pygame.font.SysFont(Variables.font_family, self.font_size)
        self.clock_seconds = (
            Variables.initial_simulation_hour * Variables.seconds_per_hour
            + Variables.initial_simulation_minute * Variables.seconds_per_minute
            + Variables.initial_simulation_second
        )

    def draw_line_radar(
            self,
            start_x: int | float,
            start_y: int | float,
            end_x: int | float,
            end_y: int | float,
            color: tuple[int, int, int],
            width: int = Variables.radar_line_width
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
            width: int = Variables.screen_line_width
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
            border: int = Variables.radar_rect_border_width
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
            "restricted": Variables.color_restricted_airspace,
            "ctr": Variables.color_ctr,
        }.get(area.category, Variables.color_airspace)

        if area.type == "circle" and area.center_converted is not None:
            center = self.world_to_screen(area.center_converted)
            radius = max(
                Variables.airspace_min_circle_radius_px,
                round(area.radius * self.camera.zoom),
            )
            pygame.draw.circle(
                self.surface,
                color,
                center,
                radius,
                Variables.airspace_line_width,
            )
            self.draw_area_label(area, center, color)
            return

        coordinates = area.coordinates_converted
        if len(coordinates) < 2:
            return
        screen_coordinates = [self.world_to_screen(point) for point in coordinates]
        pygame.draw.lines(
            self.surface,
            color,
            True,
            screen_coordinates,
            Variables.airspace_line_width,
        )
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
        line_width = max(
            Variables.airspace_label_min_width_px,
            text_width + Variables.airspace_label_horizontal_padding_px,
        )
        left, right = center[0] - line_width // 2, center[0] + line_width // 2
        top = center[1] - (self.font_size + Variables.airspace_label_border_margin_px)
        bottom = center[1] + self.font_size + Variables.airspace_label_border_margin_px
        pygame.draw.line(
            self.surface, color, (left, top), (right, top), Variables.airspace_line_width
        )
        pygame.draw.line(
            self.surface, color, (left, bottom), (right, bottom), Variables.airspace_line_width
        )
        if upper_surface:
            self.surface.blit(
                upper_surface,
                upper_surface.get_rect(
                    center=(center[0], center[1] - Variables.airspace_label_vertical_offset_px)
                ),
            )
        if lower_surface:
            self.surface.blit(
                lower_surface,
                lower_surface.get_rect(
                    center=(center[0], center[1] + Variables.airspace_label_vertical_offset_px)
                ),
            )

    @staticmethod
    def format_airspace_level(altitude: int | None) -> str:
        if altitude is None:
            return ""
        if altitude == 0:
            return Variables.airspace_altitude_ground_label
        if altitude >= Variables.transition_level_fl * 100:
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
            text = self.font.render(label, True, Variables.color_ctr)
            self.surface.blit(text, text.get_rect(center=screen_center))

        for runway in aerodrome["runways"]:
            start = runway["threshold_1_converted"]
            end = runway["threshold_2_converted"]
            self.draw_line_radar(
                *start, *end, Variables.color_runway_map, Variables.runway_line_width
            )
            self.draw_localizer(runway)

    def draw_localizer(self, runway: dict):
        active_end = runway.get("active_end", 1)
        threshold, direction = get_localizer_geometry(runway, active_end)

        dash_length = Variables.localizer_dash_length_nm
        gap_length = Variables.localizer_gap_length_nm
        localizer_length = Variables.localizer_length_nm
        if dash_length <= 0 or gap_length < 0 or localizer_length <= 0:
            return

        distance = 0.0
        while distance < localizer_length:
            dash_end = min(distance + dash_length, localizer_length)
            self.draw_line_radar(
                threshold[0] + direction[0] * distance,
                threshold[1] + direction[1] * distance,
                threshold[0] + direction[0] * dash_end,
                threshold[1] + direction[1] * dash_end,
                Variables.color_localizer,
                Variables.localizer_line_width,
            )
            distance = dash_end + gap_length

        perpendicular = (-direction[1], direction[0])
        for guide_distance in Variables.localizer_guide_distances_nm:
            if not 0 <= guide_distance <= localizer_length:
                continue
            center_x = threshold[0] + direction[0] * guide_distance
            center_y = threshold[1] + direction[1] * guide_distance
            half_width = Variables.localizer_guide_half_width_nm
            self.draw_line_radar(
                center_x - perpendicular[0] * half_width,
                center_y - perpendicular[1] * half_width,
                center_x + perpendicular[0] * half_width,
                center_y + perpendicular[1] * half_width,
                Variables.color_localizer,
                Variables.localizer_line_width,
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
                self.draw_line_radar(
                    *start, *end, Variables.color_route, Variables.route_line_width
                )
                elapsed_route_distance += math.dist(start, end)
                eta_seconds = (
                    self.clock_seconds
                    + elapsed_route_distance * Variables.seconds_per_hour / acft.gs
                    if acft.gs > 0
                    else None
                )
                eta = (
                    self.format_clock_time(eta_seconds)
                    if eta_seconds is not None
                    else Variables.route_eta_unavailable
                )
                point_x = world_to_screen_x(end[0], self.camera.cam_offset_x, self.camera.zoom)
                point_y = world_to_screen_y(end[1], self.camera.cam_offset_y, self.camera.zoom)
                self.draw_route_eta(
                    (
                        round(point_x) + Variables.route_eta_offset_x,
                        round(point_y) - Variables.route_eta_offset_y,
                    ),
                    eta,
                )

        self.draw_aircraft_label(acft)

    @staticmethod
    def format_clock_time(seconds: float) -> str:
        seconds_in_day = Variables.seconds_per_day
        time_of_day = int(seconds) % seconds_in_day
        hours, remainder = divmod(time_of_day, Variables.seconds_per_hour)
        minutes, seconds = divmod(remainder, Variables.seconds_per_minute)
        return f"{hours:02d}:{minutes:02d}"

    def draw_route_eta(self, position: tuple[int, int], eta: str):
        rendered = self.font.render(eta, True, Variables.color_route)
        rect = rendered.get_rect(topleft=position)
        pygame.draw.rect(
            self.surface,
            Variables.color_black,
            rect.inflate(
                Variables.route_eta_background_padding_x,
                Variables.route_eta_background_padding_y,
            ),
        )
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

        if Variables.label_background_enabled:
            label_background = pygame.Surface(label.rect.size, pygame.SRCALPHA)
            label_background.fill(Variables.color_label_background_rgba)
            self.surface.blit(label_background, label.rect.topleft)
        if acft.selected:
            pygame.draw.rect(
                self.surface,
                Variables.color_label_selected,
                label.rect,
                Variables.label_selection_border_width,
            )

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
            Variables.label_leader_line_width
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
                    Variables.color_error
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
                color = Variables.color_white
            elif self.point_color == 'B':
                color = Variables.color_black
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

        clock_rect = pygame.Rect(
            main_menu.width - Variables.menu_clock_right_offset,
            Variables.menu_status_top,
            Variables.menu_clock_width,
            Variables.menu_status_height,
        )
        pygame.draw.rect(self.surface, Variables.menu_status_background, clock_rect)
        pygame.draw.rect(
            self.surface,
            Variables.color_white,
            clock_rect,
            Variables.menu_status_border_width,
        )
        clock_text = self.font.render(
            self.format_clock_time(self.clock_seconds),
            True,
            Variables.color_white,
        )
        self.surface.blit(clock_text, clock_text.get_rect(center=clock_rect.center))

        transition_rect = pygame.Rect(
            main_menu.width - Variables.menu_transition_right_offset,
            Variables.menu_status_top,
            Variables.menu_transition_width,
            Variables.menu_status_height,
        )
        pygame.draw.rect(self.surface, Variables.menu_status_background, transition_rect)
        pygame.draw.rect(
            self.surface,
            Variables.color_white,
            transition_rect,
            Variables.menu_status_border_width,
        )
        transition_text = self.font.render(
            f"TL FL{Variables.transition_level_fl:03d}",
            True,
            Variables.color_white,
        )
        self.surface.blit(transition_text, transition_text.get_rect(center=transition_rect.center))

    def draw_menu_button(self, button: GenericButton):
        # Draw BG
        self.draw_fixed_rect_from_rect_radar(button.rect, button.get_bg_color())
        self.draw_fixed_rect_from_rect_radar(
            button.rect,
            button.get_margin_color(),
            Variables.menu_button_border_width,
        )

        # Draw text
        text = str(button.txt)
        font_size = self.font_size
        button_font = self.font
        while font_size > Variables.menu_font_min_size:
            button_font = pygame.font.SysFont(Variables.font_family, font_size)
            if button_font.size(text)[0] <= button.width - Variables.menu_text_horizontal_padding:
                break
            font_size -= 1
        text_surface = button_font.render(text, True, button.txt_color)
        mid_x = button.rect.centerx
        mid_y = button.rect.centery
        rect = text_surface.get_rect(center=(mid_x, mid_y))
        self.surface.blit(text_surface, rect)
