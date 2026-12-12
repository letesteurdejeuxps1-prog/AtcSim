import pygame

from pages.Variables import Variables
from pages.radar.data.aircraft_data.Aircraft import Aircraft
from pages.radar.view.menus.GenericWindow import GenericWindow


class InfoWindow(GenericWindow):
    def __init__(
        self,
        pos_x: int,
        pos_y: int,
    ):
        super().__init__(
            pos_x,
            pos_y,
            Variables.info_window_geometry[2],
            Variables.info_window_geometry[3],
            Variables.info_window_title,
        )
        self.visible = False
        self.aircraft: Aircraft | None = None

    def set_aircraft(self, aircraft: Aircraft):
        self.aircraft = aircraft

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        if not self.visible:
            return
        super().draw(surface, font)
        aircraft = self.aircraft
        if aircraft is None:
            surface.blit(
                font.render(
                    Variables.no_aircraft_selected_text,
                    True,
                    Variables.color_text_secondary,
                ),
                (
                    self.pos_x + Variables.info_content_left,
                    self.pos_y + self.title_bar_height + Variables.info_empty_text_y,
                ),
            )
            return

        first_line = (
            f"{aircraft.callsign} | Type {aircraft.type} | "
            f"WTC/{aircraft.wtc} | SSR/{aircraft.squawk}"
        )
        self.draw_line(
            surface,
            font,
            first_line,
            self.pos_y + self.title_bar_height + Variables.info_first_line_y,
        )
        self.draw_line(
            surface,
            font,
            f"Route: {aircraft.route}",
            self.pos_y + self.title_bar_height + Variables.info_second_line_y,
        )

    def draw_line(
        self,
        surface: pygame.Surface,
        font: pygame.font.Font,
        text: str,
        y: int,
    ):
        rendered = font.render(text, True, Variables.color_white)
        content_rect = pygame.Rect(
            self.pos_x + Variables.info_content_left,
            y,
            self.width - Variables.info_content_right_margin,
            font.get_height(),
        )
        surface.blit(
            rendered,
            content_rect.topleft,
            area=pygame.Rect(
                0,
                0,
                min(content_rect.width, rendered.get_width()),
                content_rect.height,
            ),
        )
