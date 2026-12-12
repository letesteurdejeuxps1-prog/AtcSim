import math

import pygame

from pages.Variables import Variables
from pages.radar.data.aircraft_data.Aircraft import Aircraft
from pages.radar.data.airspace_data.Point import Point
from pages.radar.helpers.conversion_helper import world_to_screen_x, world_to_screen_y


QDMTarget = tuple[float, float] | Aircraft | Point


class QDMLine:
    def __init__(self, start: QDMTarget, end: QDMTarget):
        self.start = start
        self.end = end

    @staticmethod
    def get_position(target: QDMTarget) -> tuple[float, float]:
        if isinstance(target, tuple):
            return target
        return target.pos_x, target.pos_y

    def get_geometry(self):
        start_x, start_y = self.get_position(self.start)
        end_x, end_y = self.get_position(self.end)
        delta_x = end_x - start_x
        delta_y = end_y - start_y
        distance = math.hypot(delta_x, delta_y)
        heading = math.degrees(math.atan2(delta_x, delta_y)) % 360
        return (
            (start_x, start_y),
            (end_x, end_y),
            heading,
            (heading + 180) % 360,
            distance,
        )


class QDMTool:
    hit_tolerance = Variables.qdm_hit_tolerance_px
    color = Variables.color_qdm

    def __init__(self):
        self.active = False
        self.start: QDMTarget | None = None
        self.preview_position: tuple[float, float] | None = None
        self.lines: list[QDMLine] = []

    def set_active(self, active: bool):
        self.active = active
        if not active:
            self.start = None
            self.preview_position = None

    def set_button_selected(self, selected: bool):
        self.set_active(selected)

    def add_point(self, endpoint: QDMTarget) -> bool:
        if not self.active:
            return False
        if self.start is None:
            self.start = endpoint
            return True

        self.lines.append(QDMLine(self.start, endpoint))
        self.set_active(False)
        return True

    def update_preview(self, position: tuple[float, float]):
        if self.active and self.start is not None:
            self.preview_position = position

    @staticmethod
    def screen_position(position, camera) -> tuple[int, int]:
        return (
            round(world_to_screen_x(position[0], camera.cam_offset_x, camera.zoom)),
            round(world_to_screen_y(position[1], camera.cam_offset_y, camera.zoom)),
        )

    def delete_at(self, mouse_pos: tuple[int, int], camera) -> bool:
        for index in range(len(self.lines) - 1, -1, -1):
            line = self.lines[index]
            start, end, *_ = line.get_geometry()
            screen_start = self.screen_position(start, camera)
            screen_end = self.screen_position(end, camera)
            if self.distance_to_segment(mouse_pos, screen_start, screen_end) <= self.hit_tolerance:
                del self.lines[index]
                return True
        return False

    @staticmethod
    def distance_to_segment(point, start, end) -> float:
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        length_squared = dx * dx + dy * dy
        if length_squared == 0:
            return math.dist(point, start)
        fraction = max(
            0.0,
            min(
                1.0,
                ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy)
                / length_squared,
            ),
        )
        closest = (start[0] + fraction * dx, start[1] + fraction * dy)
        return math.dist(point, closest)

    def draw(self, surface: pygame.Surface, camera, font: pygame.font.Font):
        for line in self.lines:
            self.draw_line(surface, camera, font, line)

        if self.active and self.start is not None and self.preview_position is not None:
            self.draw_line(
                surface,
                camera,
                font,
                QDMLine(self.start, self.preview_position),
            )

    def draw_line(self, surface, camera, font, line: QDMLine):
        start, end, heading, reciprocal, distance = line.get_geometry()
        screen_start = self.screen_position(start, camera)
        screen_end = self.screen_position(end, camera)
        pygame.draw.line(
            surface,
            self.color,
            screen_start,
            screen_end,
            Variables.qdm_line_width,
        )

        self.draw_text(
            surface,
            font,
            f"{heading:.1f}°",
            screen_start,
        )
        self.draw_text(
            surface,
            font,
            f"{reciprocal:.1f}°",
            screen_end,
        )
        midpoint = (
            (screen_start[0] + screen_end[0]) // 2,
            (screen_start[1] + screen_end[1]) // 2,
        )
        self.draw_text(surface, font, f"{distance:.1f} NM", midpoint)

    def draw_text(self, surface, font, text: str, position):
        rendered = font.render(text, True, self.color)
        rect = rendered.get_rect(center=position)
        background = rect.inflate(
            Variables.qdm_label_background_padding_x,
            Variables.qdm_label_background_padding_y,
        )
        pygame.draw.rect(surface, Variables.color_qdm_text_background, background)
        surface.blit(rendered, rect)
