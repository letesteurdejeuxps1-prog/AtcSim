import pygame

from pages.radar.data.aircraft_data.Aircraft import Aircraft
from pages.radar.view.menus.GenericWindow import GenericWindow


class InfoWindow(GenericWindow):
    def __init__(
        self,
        pos_x: int,
        pos_y: int,
    ):
        super().__init__(pos_x, pos_y, 500, 90, "Aircraft info")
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
                font.render("Select an aircraft.", True, (190, 190, 190)),
                (self.pos_x + 12, self.pos_y + self.title_bar_height + 12),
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
            self.pos_y + self.title_bar_height + 8,
        )
        self.draw_line(
            surface,
            font,
            f"Route: {aircraft.route}",
            self.pos_y + self.title_bar_height + 32,
        )

    def draw_line(
        self,
        surface: pygame.Surface,
        font: pygame.font.Font,
        text: str,
        y: int,
    ):
        rendered = font.render(text, True, (255, 255, 255))
        content_rect = pygame.Rect(
            self.pos_x + 12,
            y,
            self.width - 24,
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
