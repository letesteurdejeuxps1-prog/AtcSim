import pygame

from pages.Variables import Variables
from pages.radar.view.menus.GenericButton import GenericButton
from pages.radar.view.menus.GenericWindow import GenericWindow


class AerodromeWindow(GenericWindow):
    def __init__(self, pos_x: int, pos_y: int, width: int, height: int):
        super().__init__(
            pos_x,
            pos_y,
            width,
            height,
            Variables.aerodrome_window_title,
        )
        self.visible = False
        self.entries: list[tuple[str, dict]] = []
        self.buttons_by_row: dict[int, GenericButton] = {}
        self.scroll_offset = 0
        self.update_rect()

    def set_aerodromes(self, aerodromes: list[dict]):
        self.entries = []
        self.buttons_by_row = {}
        for aerodrome in aerodromes:
            self.entries.append(("aerodrome", aerodrome))
            if not aerodrome["runways"]:
                self.entries.append(("empty", aerodrome))
                continue

            for runway in aerodrome["runways"]:
                self.entries.append(("runway", runway))
                self.buttons_by_row[len(self.entries) - 1] = GenericButton(
                    0,
                    0,
                    Variables.aerodrome_window_switch_button_text,
                    Variables.aerodrome_window_switch_button_width,
                    Variables.aerodrome_window_switch_button_height,
                    self.switch_runway,
                    runway,
                )

        self.scroll_offset = 0
        self.update_rect()

    def get_visible_row_count(self) -> int:
        content_height = (
            self.height
            - self.title_bar_height
            - Variables.aerodrome_window_content_top
            - Variables.aerodrome_window_content_bottom
        )
        return max(1, content_height // Variables.aerodrome_window_row_height)

    def update_rect(self):
        super().update_rect()
        visible_count = self.get_visible_row_count()
        max_offset = max(0, len(self.entries) - visible_count)
        self.scroll_offset = min(self.scroll_offset, max_offset)
        visible_entries = self.entries[
            self.scroll_offset:self.scroll_offset + visible_count
        ]
        self.button_list = []
        for visible_row, _ in enumerate(visible_entries):
            entry_index = self.scroll_offset + visible_row
            button = self.buttons_by_row.get(entry_index)
            if button is None:
                continue
            button.rect.topleft = (
                self.pos_x + self.width
                - Variables.aerodrome_window_horizontal_margin
                - Variables.aerodrome_window_switch_button_width,
                self.pos_y + self.title_bar_height
                + Variables.aerodrome_window_content_top
                + visible_row * Variables.aerodrome_window_row_height,
            )
            self.button_list.append(button)

    @staticmethod
    def switch_runway(runway: dict):
        runway["active_end"] = 2 if runway.get("active_end", 1) == 1 else 1

    def get_runway_text(self, runway: dict) -> str:
        active_end = runway.get("active_end", 1)
        runway_name = runway.get(f"name_{active_end}", "?")
        text = f"{Variables.aerodrome_window_runway_prefix}{runway_name}"
        intercept_altitude = runway.get(f"intercept_alt_{active_end}")
        if intercept_altitude not in (None, ""):
            text += Variables.aerodrome_window_ils_gp_template.format(
                altitude=intercept_altitude,
            )
        return text

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        if not self.visible:
            return
        super().draw(surface, font)
        visible_entries = self.entries[
            self.scroll_offset:self.scroll_offset + self.get_visible_row_count()
        ]
        for visible_row, (entry_type, entry_data) in enumerate(visible_entries):
            y = (
                self.pos_y + self.title_bar_height
                + Variables.aerodrome_window_content_top
                + visible_row * Variables.aerodrome_window_row_height
            )
            if entry_type == "aerodrome":
                icao = entry_data.get("icao", "")
                name = entry_data.get("name", "")
                heading = f"{icao} - {name}" if icao and name else icao or name
                color = Variables.aerodrome_window_heading_color
            elif entry_type == "empty":
                heading = Variables.aerodrome_window_missing_runways_text
                color = Variables.color_text_muted
            else:
                heading = self.get_runway_text(entry_data)
                color = Variables.aerodrome_window_runway_color

            rendered = font.render(heading, True, color)
            button = self.buttons_by_row.get(self.scroll_offset + visible_row)
            available_width = (
                button.rect.left
                - self.pos_x
                - Variables.aerodrome_window_horizontal_margin
                - Variables.aerodrome_window_button_gap
                if button is not None
                else self.width - Variables.aerodrome_window_horizontal_margin * 2
            )
            surface.blit(
                rendered,
                (self.pos_x + Variables.aerodrome_window_horizontal_margin, y + 3),
                area=pygame.Rect(
                    0,
                    0,
                    min(available_width, rendered.get_width()),
                    rendered.get_height(),
                ),
            )

    def handle_event(self, event: pygame.event.Event) -> bool:
        if (
            self.visible
            and event.type == pygame.MOUSEWHEEL
            and self.rect.collidepoint(pygame.mouse.get_pos())
        ):
            max_offset = max(
                0,
                len(self.entries) - self.get_visible_row_count(),
            )
            self.scroll_offset = max(
                0,
                min(max_offset, self.scroll_offset - event.y),
            )
            self.update_rect()
            return True
        return False
