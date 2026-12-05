import pygame

from pages.radar.data.aircraft_data.Aircraft import Aircraft
from pages.radar.view.menus.ClickableButton import ClickableButton
from pages.radar.view.menus.GenericButton import GenericButton
from pages.radar.view.menus.GenericWindow import GenericWindow


class BrightWindow(GenericWindow):
    width = 220
    height = 400
    list_row_height = 22

    def __init__(self, pos_x: int, pos_y: int):
        super().__init__(pos_x, pos_y, self.width, self.height, "Bright")
        self.visible = False
        self.input_buffer = ""
        self.bright_squawks: list[str] = []
        self.bright_aircraft: set[Aircraft] = set()
        self.list_scroll = 0
        self.select_armed = False
        self.visibility_changed_callback = None

        self.keypad_buttons = []
        digits = ("1", "2", "3", "4", "5", "6", "7", "8", "9", "DEL", "0", "")
        for index, digit in enumerate(digits):
            row, column = divmod(index, 3)
            button = GenericButton(
                pos_x + 14 + column * 64,
                pos_y + 72 + row * 34,
                digit,
                54,
                29,
                self.delete_digit if digit == "DEL" else self.append_digit if digit else None,
                None if digit == "DEL" else digit or None,
            )
            self.keypad_buttons.append(button)
        self.button_list.extend(self.keypad_buttons)
        self.select_button = ClickableButton(
            pos_x + 14,
            pos_y + self.height - 42,
            "SELECT",
            self.width - 28,
            30,
            self.toggle_select_mode,
        )
        self.button_list.append(self.select_button)
        self.update_rect()

    @property
    def squawk_list_rect(self) -> pygame.Rect:
        return pygame.Rect(
            self.pos_x + 12,
            self.pos_y + 248,
            self.width - 24,
            self.height - 302,
        )

    def update_rect(self):
        super().update_rect()
        for index, button in enumerate(self.keypad_buttons):
            row, column = divmod(index, 3)
            button.rect.topleft = (
                self.pos_x + 14 + column * 64,
                self.pos_y + 72 + row * 34,
            )
        self.select_button.rect.topleft = (
            self.pos_x + 14,
            self.pos_y + self.height - 42,
        )

    def close(self, args=None):
        self.select_armed = False
        self.select_button.selected = False
        super().close(args)

    def place_away_from(self, windows, screen_size: tuple[int, int]):
        screen_width, screen_height = screen_size
        margin = 10
        candidates = (
            (screen_width - self.width - margin, 60),
            (screen_width - self.width - margin, screen_height - self.height - margin),
            (margin, 60),
            (margin, screen_height - self.height - margin),
        )
        visible_windows = [
            window.rect
            for window in windows
            if window is not self and window.visible
        ]
        for x, y in candidates:
            candidate = pygame.Rect(x, y, self.width, self.height)
            if (
                candidate.left >= 0
                and candidate.top >= 50
                and candidate.right <= screen_width
                and candidate.bottom <= screen_height
                and not any(candidate.colliderect(rect) for rect in visible_windows)
            ):
                self.pos_x, self.pos_y = x, y
                self.update_rect()
                return
        command_windows = [
            window.rect
            for window in windows
            if window is not self and window.visible and window.title == "Commands"
        ]
        for x, y in candidates:
            candidate = pygame.Rect(x, y, self.width, self.height)
            if (
                candidate.left >= 0
                and candidate.top >= 50
                and candidate.right <= screen_width
                and candidate.bottom <= screen_height
                and not any(candidate.colliderect(rect) for rect in command_windows)
            ):
                self.pos_x, self.pos_y = x, y
                self.update_rect()
                return

    def append_digit(self, digit: str):
        if len(self.input_buffer) >= 4:
            return
        self.input_buffer += digit
        if len(self.input_buffer) == 4:
            if self.input_buffer not in self.bright_squawks:
                self.bright_squawks.append(self.input_buffer)
                self.list_scroll = max(0, len(self.bright_squawks) - 5)
            self.input_buffer = ""

    def delete_digit(self, args=None):
        self.input_buffer = self.input_buffer[:-1]

    def toggle_select_mode(self, args=None):
        self.select_armed = self.select_button.selected

    def toggle_aircraft_brightness(self, aircraft: Aircraft):
        squawk = self.normalize_squawk(aircraft.squawk)
        if self.is_aircraft_bright(aircraft):
            if squawk in self.bright_squawks:
                self.bright_squawks.remove(squawk)
            self.bright_aircraft.discard(aircraft)
        else:
            self.bright_aircraft.add(aircraft)
        self.select_armed = False
        self.select_button.selected = False
        self.list_scroll = min(self.list_scroll, max(0, len(self.bright_squawks) - 1))

    def is_aircraft_bright(self, aircraft: Aircraft) -> bool:
        return (
            aircraft in self.bright_aircraft
            or self.normalize_squawk(aircraft.squawk) in self.bright_squawks
        )

    @staticmethod
    def normalize_squawk(squawk) -> str:
        value = str(squawk).strip()
        return value.zfill(4) if value.isdigit() and len(value) <= 4 else value

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        if not self.visible:
            return
        super().draw(surface, font)
        self._draw_text(surface, font, self.input_buffer or "----", (255, 255, 255),
                        (self.pos_x + 12, self.pos_y + 34))
        self._draw_text(surface, font, "Click a squawk to remove", (190, 190, 190),
                        (self.pos_x + 12, self.pos_y + 218))

        list_rect = self.squawk_list_rect
        pygame.draw.rect(surface, (55, 55, 55), list_rect)
        visible_count = max(1, list_rect.height // self.list_row_height)
        self.list_scroll = min(self.list_scroll, max(0, len(self.bright_squawks) - visible_count))
        for row, squawk in enumerate(
            self.bright_squawks[self.list_scroll:self.list_scroll + visible_count]
        ):
            row_y = list_rect.y + row * self.list_row_height
            self._draw_text(surface, font, squawk, (255, 255, 255), (list_rect.x + 6, row_y + 2))
            self._draw_text(surface, font, "X", (255, 100, 100),
                            (list_rect.right - 20, row_y + 2))

    @staticmethod
    def _draw_text(surface, font, text, color, position):
        surface.blit(font.render(str(text), True, color), position)

    def mouse_down(self, mouse_pos: tuple[int, int]) -> bool:
        if not self.visible:
            return False
        if super().mouse_down(mouse_pos):
            if self.squawk_list_rect.collidepoint(mouse_pos):
                row = (mouse_pos[1] - self.squawk_list_rect.y) // self.list_row_height
                index = self.list_scroll + row
                if 0 <= index < len(self.bright_squawks):
                    self.bright_squawks.pop(index)
                    self.list_scroll = min(self.list_scroll, max(0, len(self.bright_squawks) - 1))
            return True
        return False

    def handle_event(self, event: pygame.event.Event) -> bool:
        if (
            self.visible
            and event.type == pygame.MOUSEWHEEL
            and self.squawk_list_rect.collidepoint(pygame.mouse.get_pos())
        ):
            self.list_scroll = max(
                0,
                min(
                    self.list_scroll - event.y,
                    max(0, len(self.bright_squawks) - 1),
                ),
            )
            return True
        return False
