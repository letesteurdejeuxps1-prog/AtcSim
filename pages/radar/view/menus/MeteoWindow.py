import pygame

from pages.Variables import Variables
from pages.radar.view.menus.GenericWindow import GenericWindow


class MeteoWindow(GenericWindow):
    def __init__(self, pos_x: int, pos_y: int):
        super().__init__(
            pos_x,
            pos_y,
            Variables.meteo_window_geometry[2],
            Variables.meteo_window_geometry[3],
            Variables.meteo_window_title,
        )
        self.visible = False

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        if not self.visible:
            return

        super().draw(surface, font)
        rows = (
            ("QNH", Variables.qnh_placeholder),
            ("Transition level", f"FL{Variables.transition_level_fl:03d}"),
        )
        for row, (label, value) in enumerate(rows):
            y = (
                self.pos_y + self.title_bar_height + Variables.meteo_content_top
                + row * Variables.meteo_row_step
            )
            surface.blit(
                font.render(label, True, Variables.color_text_light),
                (self.pos_x + Variables.meteo_label_x, y),
            )
            surface.blit(
                font.render(value, True, Variables.color_white),
                (self.pos_x + Variables.meteo_value_x, y),
            )
