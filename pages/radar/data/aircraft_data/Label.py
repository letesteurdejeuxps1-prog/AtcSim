import math

import pygame

from pages.Variables import Variables
from pages.radar.helpers.conversion_helper import (
    world_to_screen_x,
    world_to_screen_y
)
from pages.radar.helpers.level_helper import format_label_level


class Label:

    def __init__(self):

        # --------------------------------------------------------------
        # Position relative to aircraft, WORLD coordinates
        # --------------------------------------------------------------

        self.offset_x = Variables.label_initial_offset_x
        self.offset_y = Variables.label_initial_offset_y

        # --------------------------------------------------------------
        # Dragging
        # --------------------------------------------------------------

        self.dragging = False
        self.hovered_field = False
        self.drag_offset_x = 0
        self.drag_offset_y = 0

        # --------------------------------------------------------------
        # Display
        # --------------------------------------------------------------

        self.line_height = Variables.label_line_height
        self.buffer = Variables.label_field_buffer
        self.field_padding_x = Variables.label_field_padding_x
        self.field_padding_y = Variables.label_field_padding_y
        self.border_padding = Variables.label_border_padding
        self.field_hover_color = Variables.color_label_hover

        # --------------------------------------------------------------
        # Data
        # --------------------------------------------------------------

        self.ssr_display = ""
        self.msg_special = ""
        self.msg_app = ""
        self.callsign = ""
        self.next_sector = ""
        self.act_level = ""
        self.climb_descend_maintain = ""
        self.req_level = ""
        self.next_point = ""
        self.pfl = ""
        self.tfl = ""
        self.ecl = ""
        self.copx = ""
        self.gs = ""
        self.req_vertical_speed = ""
        self.act_vertical_speed = ""

        # --------------------------------------------------------------
        # Layout
        # --------------------------------------------------------------

        self.lines = []

        # {
        #     "field_name": pygame.Rect(...)
        # }
        self.field_rects = {}

        # Overall label rectangle
        self.rect = pygame.Rect(0, 0, 0, 0)

        self.should_display_mode_a = True
        self.should_display_mode_s = True
        self.should_display_mode_v = True

    # ==================================================================
    # POSITION
    # ==================================================================

    def get_world_position(self, aircraft):
        return (
            aircraft.pos_x + self.offset_x,
            aircraft.pos_y + self.offset_y
        )

    # ==================================================================
    # BUILD DATA
    # ==================================================================

    def build_label(self, aircraft):

        if self.should_display_mode_a:
            ssr_code = ("ssr", str(aircraft.squawk))
        else:
            ssr_code = ("ssr", '')

        if self.should_display_mode_s:
            callsign = ("callsign", aircraft.callsign)
        else:
            callsign = ("callsign", '')

        squawk_status = {
            "7500": "HI",
            "7600": "CF",
            "7601": "CF",
            "7700": "EM",
            "1000": "VFR",
            "2000": "VFR",
            "7000": "VFR",
        }.get(str(aircraft.squawk), "")

        if self.should_display_mode_v:
            velocity_data = [
                ("gs", f"{round(aircraft.gs)} {Variables.label_speed_unit}"),
            ]
            if aircraft.fixed_vertical_speed and aircraft.rate_of_climb_req != 0:
                requested_vertical_speed = (
                    "req_vertical_speed",
                    f"{aircraft.rate_of_climb_req} "
                    f"{Variables.label_vertical_speed_unit}",
                )
            else:
                requested_vertical_speed = None
            actual_vertical_speed = round(aircraft.rate_of_climb_act)
            if actual_vertical_speed != 0:
                actual_vertical_speed_field = (
                    "act_vertical_speed",
                    f"{actual_vertical_speed} "
                    f"{Variables.label_vertical_speed_unit}",
                )
            else:
                actual_vertical_speed_field = None

            vertical_speed_fields = [
                field
                for field in (
                    requested_vertical_speed,
                    actual_vertical_speed_field,
                )
                if field is not None
            ]
            if vertical_speed_fields:
                velocity_data.append(
                    ("velocity_separator", Variables.label_velocity_separator)
                )
                velocity_data.extend(vertical_speed_fields)
        else:
            velocity_data = [
                ("gs", ''),
                ("req_vertical_speed", ''),
                ("act_vertical_speed", ''),
            ]

        level_data = [
            ("act_level", format_label_level(aircraft.altitude_act)),
        ]
        if format_label_level(aircraft.altitude_act) != format_label_level(aircraft.altitude_req):
            level_data.extend([
                ("level_separator", "/"),
                ("req_level", format_label_level(aircraft.altitude_req)),
            ])
        level_data.append(("nav_mode", aircraft.nav_mode))

        lines = [
            [
                ssr_code,
                ("msg_special", self.msg_special),
                ("msg_app", self.msg_app),
            ],
            [
                callsign,
                ("squawk_status", squawk_status if self.should_display_mode_s else ""),
                ("next_sector", self.next_sector),
            ],
            level_data,
            [
                ("pfl", self.pfl),
                ("tfl", self.tfl),
                ("ecl", self.ecl),
                ("copx", self.copx),
            ],
            velocity_data
        ]
        self.lines = [
            visible_fields
            for line in lines
            if (visible_fields := [
                (field_name, field_value)
                for field_name, field_value in line
                if field_value != ""
            ])
        ]

    # ==================================================================
    # UPDATE LAYOUT
    # ==================================================================

    def update_layout(self, aircraft, camera, font):

        self.build_label(aircraft)

        label_x, label_y = self.get_world_position(aircraft)

        screen_x = int(
            world_to_screen_x(
                label_x,
                camera.cam_offset_x,
                camera.zoom
            )
        )

        screen_y = int(
            world_to_screen_y(
                label_y,
                camera.cam_offset_y,
                camera.zoom
            )
        )

        self.field_rects.clear()

        current_y = screen_y + self.border_padding
        max_right = screen_x + self.border_padding

        for line in self.lines:

            current_x = screen_x + self.border_padding

            for field_name, field_value in line:

                text_surface = font.render(
                    str(field_value),
                    True,
                    Variables.color_white,
                )

                field_rect = pygame.Rect(
                    current_x - self.field_padding_x,
                    current_y - self.field_padding_y,
                    text_surface.get_width() + self.field_padding_x * 2,
                    self.line_height
                )

                self.field_rects[field_name] = field_rect

                current_x += (
                    text_surface.get_width()
                    + self.buffer
                )

                max_right = max(
                    max_right,
                    current_x
                )

            current_y += self.line_height

        self.rect = pygame.Rect(
            screen_x,
            screen_y,
            max_right - screen_x + self.border_padding,
            len(self.lines) * self.line_height + self.border_padding * 2
        )

    # ==================================================================
    # FIELD HIT TEST
    # ==================================================================

    def get_field_at(self, mouse_pos):

        for field_name, rect in self.field_rects.items():

            if rect.collidepoint(mouse_pos):
                return field_name

        return None

    # ==================================================================
    # LABEL HIT TEST
    # ==================================================================

    def contains_point(self, mouse_pos):

        return self.rect.collidepoint(mouse_pos)

    # ==================================================================
    # DRAGGING
    # ==================================================================

    def mouse_down(self, mouse_pos, camera, aircraft):

        if not self.contains_point(mouse_pos):
            return False

        world_x = (
            mouse_pos[0] + camera.cam_offset_x
        ) / camera.zoom

        world_y = (
            -(mouse_pos[1] + camera.cam_offset_y)
        ) / camera.zoom

        label_x, label_y = self.get_world_position(aircraft)

        self.drag_offset_x = world_x - label_x
        self.drag_offset_y = world_y - label_y

        self.dragging = True

        return True

    def mouse_drag(self, mouse_pos, camera, aircraft):

        if not self.dragging:
            return

        world_x = (
            mouse_pos[0] + camera.cam_offset_x
        ) / camera.zoom

        world_y = (
            -(mouse_pos[1] + camera.cam_offset_y)
        ) / camera.zoom

        label_x = world_x - self.drag_offset_x
        label_y = world_y - self.drag_offset_y

        self.offset_x = label_x - aircraft.pos_x
        self.offset_y = label_y - aircraft.pos_y

    def mouse_up(self):

        self.dragging = False

    # ==================================================================
    # LEADER LINE
    # ==================================================================

    def get_connection_point(self, aircraft, camera):

        aircraft_x = world_to_screen_x(
            aircraft.pos_x,
            camera.cam_offset_x,
            camera.zoom
        )

        aircraft_y = world_to_screen_y(
            aircraft.pos_y,
            camera.cam_offset_y,
            camera.zoom
        )

        dx = aircraft_x - self.rect.centerx
        dy = aircraft_y - self.rect.centery

        angle = math.degrees(
            math.atan2(dy, dx)
        )

        angle %= 360

        direction = round(angle / 45) % 8

        points = {
            0: (self.rect.right, self.rect.centery),
            1: (self.rect.right, self.rect.bottom),
            2: (self.rect.centerx, self.rect.bottom),
            3: (self.rect.left, self.rect.bottom),
            4: (self.rect.left, self.rect.centery),
            5: (self.rect.left, self.rect.top),
            6: (self.rect.centerx, self.rect.top),
            7: (self.rect.right, self.rect.top),
        }

        return points[direction]

    def update_hover(self, mouse_pos):
        self.hovered_field = self.get_field_at(mouse_pos)

    def set_modes_to_display_in_label(self, modes: tuple[int, int, int]):
        mode_a, mode_s, mode_v = modes
        self.should_display_mode_a = mode_a
        self.should_display_mode_s = mode_s
        self.should_display_mode_v = mode_v