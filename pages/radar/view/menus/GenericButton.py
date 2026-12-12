import pygame
from typing import Callable

from pages.Variables import Variables


class GenericButton:

    def __init__(
            self,
            pos_x: int,
            pos_y: int,
            txt: str,
            width: int = 0,
            height: int = 0,
            action: Callable[[], None] | None = None,
            arguments=None
    ):
        self.pos_x = pos_x
        self.pos_y = pos_y

        # Draw data
        self.width = width
        self.height = height

        # Colors
        self.bg_color = Variables.button_background
        self.hover_bg_color = Variables.button_hover_background
        self.pressed_bg_color = Variables.button_pressed_background

        self.margin_color = Variables.button_border
        self.hover_margin_color = Variables.button_hover_border
        self.pressed_margin_color = Variables.button_border

        self.txt_color = Variables.color_white

        # Content
        self.txt = txt

        # Action
        self.action = action
        self.arguments = arguments

        # State
        self.hovered = False
        self.pressed = False

        # Object
        self.rect = pygame.Rect(
            self.pos_x,
            self.pos_y,
            self.width,
            self.height
        )

    def update_hover(self, mouse_pos: tuple[int, int]):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def mouse_down(self, mouse_pos: tuple[int, int]):
        if self.rect.collidepoint(mouse_pos):
            self.pressed = True

    def mouse_up(self, mouse_pos: tuple[int, int]):
        was_pressed = self.pressed
        self.pressed = False

        if was_pressed and self.rect.collidepoint(mouse_pos):
            self.click()

    def click(self):
        if self.action is not None:
            self.action(self.arguments)

    def get_bg_color(self):
        if self.pressed:
            return self.pressed_bg_color

        if self.hovered:
            return self.hover_bg_color

        return self.bg_color

    def get_margin_color(self):
        if self.pressed:
            return self.pressed_margin_color

        if self.hovered:
            return self.hover_margin_color

        return self.margin_color