import pygame

from pages.radar.helpers.level_helper import TRANSITION_LEVEL_FL
from pages.radar.view.menus.GenericWindow import GenericWindow


class MeteoWindow(GenericWindow):
    def __init__(self, pos_x: int, pos_y: int):
        super().__init__(pos_x, pos_y, 300, 150, "Meteo")
        self.visible = False

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        if not self.visible:
            return

        super().draw(surface, font)
        rows = (
            ("QNH", "-- hPa"),
            ("Transition level", f"FL{TRANSITION_LEVEL_FL:03d}"),
        )
        for row, (label, value) in enumerate(rows):
            y = self.pos_y + self.title_bar_height + 18 + row * 38
            surface.blit(font.render(label, True, (220, 220, 220)), (self.pos_x + 14, y))
            surface.blit(font.render(value, True, (255, 255, 255)), (self.pos_x + 170, y))
