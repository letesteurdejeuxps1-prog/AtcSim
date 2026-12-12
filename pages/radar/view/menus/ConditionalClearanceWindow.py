import pygame

from pages.Variables import Variables
from pages.radar.data.aircraft_data.Aircraft import Aircraft
from pages.radar.view.menus.GenericWindow import GenericWindow


class ConditionalClearanceWindow(GenericWindow):
    row_height = Variables.conditional_row_height
    delete_button_size = Variables.conditional_delete_button_size

    def __init__(self, pos_x: int, pos_y: int, get_aircraft):
        super().__init__(
            pos_x,
            pos_y,
            Variables.conditional_window_geometry[2],
            Variables.conditional_window_geometry[3],
            Variables.conditional_window_title,
        )
        self.visible = False
        self.get_aircraft = get_aircraft
        self.scroll_offset = 0

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        if not self.visible:
            return
        super().draw(surface, font)
        aircraft: Aircraft | None = self.get_aircraft()
        if aircraft is None:
            self.draw_text(
                surface,
                font,
                Variables.no_aircraft_selected_text,
                Variables.conditional_content_margin,
                Variables.conditional_content_margin,
                Variables.color_text_secondary,
            )
            return

        if not aircraft.conditional_clearances:
            self.draw_text(
                surface,
                font,
                Variables.no_conditional_clearances_text,
                Variables.conditional_content_margin,
                Variables.conditional_content_margin,
                Variables.color_text_secondary,
            )
            return

        available_rows = max(
            1,
            (
                self.height - self.title_bar_height
                - Variables.conditional_content_vertical_margin
            ) // self.row_height,
        )
        self.scroll_offset = min(
            self.scroll_offset,
            max(0, len(aircraft.conditional_clearances) - available_rows),
        )
        clearances = aircraft.conditional_clearances[
            self.scroll_offset:self.scroll_offset + available_rows
        ]
        for index, clearance in enumerate(clearances):
            status = (
                Variables.conditional_fired_label
                if clearance.fired
                else Variables.conditional_pending_label
            )
            color = Variables.color_text_dim if clearance.fired else Variables.color_white
            text = (
                f"{clearance.trigger_display} => {clearance.command_display} "
                f"[{status}]"
            )
            row_y = (
                self.pos_y + self.title_bar_height + Variables.conditional_content_top
                + index * self.row_height
            )
            rendered = font.render(text, True, color)
            text_rect = pygame.Rect(
                self.pos_x + Variables.conditional_content_margin,
                row_y,
                self.width - Variables.conditional_content_margin * 2
                - self.delete_button_size - Variables.conditional_delete_gap,
                font.get_height(),
            )
            surface.blit(
                rendered,
                text_rect.topleft,
                area=pygame.Rect(
                    0,
                    0,
                    min(text_rect.width, rendered.get_width()),
                    text_rect.height,
                ),
            )
            delete_rect = self.get_delete_button_rect(index)
            pygame.draw.rect(
                surface, Variables.conditional_delete_button_background, delete_rect
            )
            pygame.draw.rect(
                surface,
                Variables.conditional_delete_button_border,
                delete_rect,
                Variables.conditional_delete_button_border_width,
            )
            cross = font.render("X", True, Variables.conditional_delete_button_text)
            surface.blit(cross, cross.get_rect(center=delete_rect.center))

    def get_delete_button_rect(self, visible_row: int) -> pygame.Rect:
        return pygame.Rect(
            self.pos_x + self.width - Variables.conditional_content_margin
            - self.delete_button_size,
            self.pos_y + self.title_bar_height + Variables.conditional_content_top
            + visible_row * self.row_height,
            self.delete_button_size,
            self.delete_button_size,
        )

    def mouse_down(self, mouse_pos: tuple[int, int]) -> bool:
        if not self.visible:
            return False
        handled = super().mouse_down(mouse_pos)
        if not handled:
            return False

        aircraft: Aircraft | None = self.get_aircraft()
        if aircraft is None:
            return True

        for visible_row, _ in enumerate(
            aircraft.conditional_clearances[
                self.scroll_offset:self.scroll_offset
            + max(
                1,
                (
                    self.height - self.title_bar_height
                    - Variables.conditional_content_vertical_margin
                ) // self.row_height,
            )
            ]
        ):
            if self.get_delete_button_rect(visible_row).collidepoint(mouse_pos):
                clearance_index = self.scroll_offset + visible_row
                aircraft.conditional_clearances.pop(clearance_index)
                self.scroll_offset = min(
                    self.scroll_offset,
                    max(0, len(aircraft.conditional_clearances) - 1),
                )
                return True
        return True

    def handle_event(self, event: pygame.event.Event) -> bool:
        if (
            self.visible
            and event.type == pygame.MOUSEWHEEL
            and self.rect.collidepoint(pygame.mouse.get_pos())
        ):
            aircraft: Aircraft | None = self.get_aircraft()
            if aircraft is not None:
                available_rows = max(
                    1,
                    (
                        self.height - self.title_bar_height
                        - Variables.conditional_content_vertical_margin
                    ) // self.row_height,
                )
                max_offset = max(
                    0,
                    len(aircraft.conditional_clearances) - available_rows,
                )
                self.scroll_offset = max(
                    0,
                    min(max_offset, self.scroll_offset - event.y),
                )
            return True
        return False

    def draw_text(
        self,
        surface: pygame.Surface,
        font: pygame.font.Font,
        text: str,
        offset_x: int,
        offset_y: int,
        color: tuple[int, int, int],
    ):
        rendered = font.render(text, True, color)
        content = pygame.Rect(
            self.pos_x + offset_x,
            self.pos_y + self.title_bar_height + offset_y,
            self.width - offset_x * 2,
            font.get_height(),
        )
        surface.blit(
            rendered,
            content.topleft,
            area=pygame.Rect(
                0,
                0,
                min(content.width, rendered.get_width()),
                content.height,
            ),
        )
