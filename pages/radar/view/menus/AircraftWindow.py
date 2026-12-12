import pygame

from pages.Variables import Variables
from pages.radar.data.aircraft_data.Aircraft import Aircraft
from pages.radar.helpers.level_helper import format_level, parse_level_input
from pages.radar.view.menus.ClickableButton import ClickableButton
from pages.radar.view.menus.GenericWindow import GenericWindow


class AircraftWindow(GenericWindow):
    row_height = Variables.aircraft_window_row_height
    fields = (
        ("Callsign", "callsign", str, False),
        ("Type", "type", str, False),
        ("Squawk", "squawk", str, True),
        ("Heading", "heading_act", int, False),
        ("Requested heading", "heading_req", int, True),
        ("Altitude", "altitude_act", int, False),
        ("Requested altitude", "altitude_req", int, True),
        ("IAS", "ias_act", int, False),
        ("Requested IAS", "ias_req", int, True),
        ("Ground speed", "gs", int, False),
        ("Vertical speed", "rate_of_climb_act", int, False),
        ("Requested vertical speed", "rate_of_climb_req", int, True),
        ("Turn rate (°/min)", "rate_of_turn_act", int, False),
        ("Requested turn rate (°/min)", "rate_of_turn_req", int, True),
        ("Route", "route", str, True),
    )

    def __init__(self, pos_x: int, pos_y: int, width: int, height: int):
        super().__init__(pos_x, pos_y, width, height, "Aircraft")
        self.visible = False
        self.aircraft: Aircraft | None = None
        self.editing_field: str | None = None
        self.edit_text = ""
        self.edit_cursor = 0
        self.error_message = ""
        self.navigation_point_names: set[str] = set()
        self.navigation_buttons = [
            ClickableButton(
                0,
                0,
                mode,
                *Variables.aircraft_window_navigation_button_size,
                self.set_navigation_mode,
                mode,
            )
            for mode in Variables.aircraft_window_navigation_modes
        ]
        self.button_list.extend(self.navigation_buttons)
        self.fixed_vertical_speed_button = ClickableButton(
            0,
            0,
            "FIX",
            *Variables.aircraft_window_fix_button_size,
            self.toggle_fixed_vertical_speed,
        )
        self.button_list.append(self.fixed_vertical_speed_button)
        self.update_rect()

    def update_rect(self):
        super().update_rect()
        for index, button in enumerate(self.navigation_buttons):
            button.rect.topleft = (
                self.pos_x + Variables.aircraft_window_navigation_button_x
                + index * Variables.aircraft_window_navigation_button_step_x,
                self.pos_y + self.title_bar_height
                + Variables.aircraft_window_navigation_button_y,
            )
        self.fixed_vertical_speed_button.rect.topleft = (
            self.pos_x + self.width - Variables.aircraft_window_fix_button_right_margin,
            self.get_value_rect(Variables.aircraft_window_fix_row).y,
        )

    def select_aircraft(self, aircraft: Aircraft):
        self.finish_edit()
        if self.aircraft is not None:
            self.aircraft.selected = False

        self.aircraft = aircraft
        aircraft.selected = True
        for button in self.navigation_buttons:
            button.selected = button.txt == aircraft.nav_mode
        self.fixed_vertical_speed_button.selected = aircraft.fixed_vertical_speed
        self.title = f"Aircraft - {aircraft.callsign}"
        self.editing_field = None
        self.error_message = ""

    def set_navigation_points(self, point_names: set[str]):
        self.navigation_point_names = {name.upper() for name in point_names}

    def close(self, args=None):
        self.finish_edit()
        super().close(args)

    def clear_selection(self):
        if self.aircraft is not None:
            self.aircraft.selected = False

        self.aircraft = None
        self.editing_field = None
        self.error_message = ""
        self.close()

    def get_value_rect(self, row: int) -> pygame.Rect:
        width = self.width - Variables.aircraft_window_value_right_margin
        if row == Variables.aircraft_window_fix_row:
            width -= Variables.aircraft_window_fix_value_width_reduction
        return pygame.Rect(
            self.pos_x + Variables.aircraft_window_value_left,
            self.pos_y + self.title_bar_height
            + Variables.aircraft_window_header_y
            + row * self.row_height,
            width,
            self.row_height - 4,
        )

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        if not self.visible:
            return

        super().draw(surface, font)
        if self.aircraft is None:
            prompt = font.render(
                Variables.aircraft_window_no_selection_text,
                True,
                Variables.color_default_text,
            )
            surface.blit(
                prompt,
                (
                    self.pos_x + Variables.aircraft_window_prompt_x,
                    self.pos_y + self.title_bar_height
                    + Variables.aircraft_window_prompt_y,
                ),
            )
            return

        surface.blit(
            font.render(
                Variables.aircraft_window_navigation_title,
                True,
                Variables.color_text_light,
            ),
            (
                self.pos_x + Variables.aircraft_window_navigation_title_x,
                self.pos_y + self.title_bar_height
                + Variables.aircraft_window_navigation_title_y,
            ),
        )
        for button in self.navigation_buttons:
            button.selected = button.txt == self.aircraft.nav_mode
            self.draw_button(surface, font, button)

        for row, (label, attribute, _, editable) in enumerate(self.fields):
            y = (
                self.pos_y + self.title_bar_height
                + Variables.aircraft_window_header_y
                + row * self.row_height
            )
            label_surface = font.render(label, True, Variables.color_text_light)
            label_rect = pygame.Rect(
                self.pos_x + Variables.aircraft_window_label_left,
                y + Variables.aircraft_window_label_top_inset,
                Variables.aircraft_window_label_width,
                self.row_height - Variables.aircraft_window_row_bottom_inset,
            )
            label_area = pygame.Rect(
                0,
                0,
                min(label_rect.width, label_surface.get_width()),
                label_surface.get_height(),
            )
            surface.blit(label_surface, label_rect.topleft, area=label_area)

            value_rect = self.get_value_rect(row)
            if row == Variables.aircraft_window_fix_row:
                self.fixed_vertical_speed_button.selected = self.aircraft.fixed_vertical_speed
                self.draw_button(surface, font, self.fixed_vertical_speed_button)
            if editable:
                pygame.draw.rect(surface, Variables.color_field_background, value_rect)
                pygame.draw.rect(
                    surface,
                    Variables.color_editing
                    if self.editing_field == attribute
                    else Variables.color_field_border,
                    value_rect,
                    1,
                )

            value = (
                self.edit_text
                if self.editing_field == attribute
                else self.get_display_value(attribute)
            )
            value_surface = font.render(value, True, Variables.color_white)
            if self.editing_field == "route" and not self.is_route_valid(self.edit_text):
                value_surface = font.render(value, True, Variables.color_error)
            text_rect = value_surface.get_rect(
                midleft=(value_rect.x + Variables.aircraft_window_value_text_inset, value_rect.centery)
            )
            value_area = pygame.Rect(
                0,
                0,
                min(
                    value_rect.width - Variables.aircraft_window_value_text_width_inset,
                    value_surface.get_width(),
                ),
                value_surface.get_height(),
            )
            surface.blit(value_surface, text_rect, area=value_area)
            if self.editing_field == attribute:
                cursor_x = text_rect.x + font.size(self.edit_text[:self.edit_cursor])[0]
                pygame.draw.line(
                    surface,
                    Variables.color_white,
                    (cursor_x, value_rect.y + Variables.aircraft_window_cursor_vertical_inset),
                    (cursor_x, value_rect.bottom - Variables.aircraft_window_cursor_vertical_inset),
                    Variables.aircraft_window_cursor_width,
                )

        if self.error_message:
            error_surface = font.render(self.error_message, True, Variables.color_error_detail)
            surface.blit(
                error_surface,
                (
                    self.pos_x + Variables.aircraft_window_label_left,
                    self.get_value_rect(len(self.fields) - 1).bottom
                    + Variables.aircraft_window_error_gap,
                ),
            )

        hint_surface = font.render(
            Variables.aircraft_window_edit_hint,
            True,
            Variables.color_text_muted,
        )
        surface.blit(
            hint_surface,
            (
                self.pos_x + Variables.aircraft_window_label_left,
                self.pos_y + self.height - Variables.aircraft_window_hint_bottom,
            ),
        )

    def get_display_value(self, attribute: str) -> str:
        value = getattr(self.aircraft, attribute)
        if attribute in ("altitude_act", "altitude_req"):
            return format_level(value)
        if attribute in ("heading_act", "ias_act", "gs"):
            return str(round(value))
        if attribute in ("rate_of_climb_act", "rate_of_climb_req"):
            return str(round(value))
        if attribute in ("rate_of_turn_act", "rate_of_turn_req"):
            return str(round(value * 60))
        return str(value)

    def mouse_down(self, mouse_pos: tuple[int, int]) -> bool:
        handled = super().mouse_down(mouse_pos)
        if not handled or self.aircraft is None:
            return handled

        for row, (_, attribute, _, editable) in enumerate(self.fields):
            if editable and self.get_value_rect(row).collidepoint(mouse_pos):
                if self.editing_field == "route" and attribute == "route":
                    self.edit_cursor = self.get_route_cursor(mouse_pos[0])
                    return True

                self.editing_field = attribute
                self.edit_text = (
                    str(getattr(self.aircraft, attribute)).upper()
                    if attribute in ("squawk", "route")
                    else ""
                )
                self.edit_cursor = len(self.edit_text)
                self.error_message = ""
                pygame.key.start_text_input()
                if attribute == "route":
                    self.edit_cursor = self.get_route_cursor(mouse_pos[0])
                return True

        self.finish_edit()
        return True

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.editing_field is None:
            return False

        if event.type == pygame.TEXTINPUT:
            text = event.text.upper() if self.editing_field == "route" else event.text
            self.edit_text = (
                self.edit_text[:self.edit_cursor]
                + text
                + self.edit_text[self.edit_cursor:]
            )
            self.edit_cursor += len(text)
            self.error_message = ""
            return True

        if event.type != pygame.KEYDOWN:
            return False

        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.save_edit()
        elif event.key == pygame.K_ESCAPE:
            self.finish_edit()
        elif event.key == pygame.K_BACKSPACE:
            if self.edit_cursor:
                self.edit_text = (
                    self.edit_text[:self.edit_cursor - 1]
                    + self.edit_text[self.edit_cursor:]
                )
                self.edit_cursor -= 1
            self.error_message = ""
        elif event.key == pygame.K_DELETE:
            if self.edit_cursor < len(self.edit_text):
                self.edit_text = (
                    self.edit_text[:self.edit_cursor]
                    + self.edit_text[self.edit_cursor + 1:]
                )
            self.error_message = ""
        elif event.key == pygame.K_LEFT:
            self.edit_cursor = max(0, self.edit_cursor - 1)
        elif event.key == pygame.K_RIGHT:
            self.edit_cursor = min(len(self.edit_text), self.edit_cursor + 1)
        elif event.key == pygame.K_HOME:
            self.edit_cursor = 0
        elif event.key == pygame.K_END:
            self.edit_cursor = len(self.edit_text)
        elif event.key == pygame.K_a and event.mod & pygame.KMOD_CTRL:
            self.edit_text = ""
            self.edit_cursor = 0

        return True

    def save_edit(self):
        if self.aircraft is None or self.editing_field is None:
            return

        field = next(field for field in self.fields if field[1] == self.editing_field)
        label, attribute, value_type, _ = field
        try:
            if attribute == "route":
                value = self.edit_text.strip().upper()
                if not self.is_route_valid(value):
                    raise ValueError
            elif attribute == "altitude_req":
                value = parse_level_input(self.edit_text)
            elif attribute == "rate_of_turn_req":
                value = value_type(self.edit_text.strip()) / 60
            else:
                value = value_type(self.edit_text.strip())
            if attribute == "heading_req" and not 0 <= value <= 360:
                raise ValueError
            if attribute in ("ias_req", "rate_of_turn_req", "altitude_req") and value < 0:
                raise ValueError
        except ValueError:
            self.error_message = (
                "Unknown route point"
                if attribute == "route"
                else f"Enter a valid {label.lower()} value"
            )
            return

        setattr(self.aircraft, attribute, value)
        if attribute == "heading_req":
            self.aircraft.requested_turn_direction = "shortest_right_tie"
        self.finish_edit()

    def set_navigation_mode(self, mode: str):
        if self.aircraft is None:
            return

        self.aircraft.nav_mode = mode
        for button in self.navigation_buttons:
            button.selected = button.txt == mode

    def toggle_fixed_vertical_speed(self, args=None):
        if self.aircraft is None:
            return

        self.aircraft.fixed_vertical_speed = not self.aircraft.fixed_vertical_speed
        self.fixed_vertical_speed_button.selected = self.aircraft.fixed_vertical_speed

    def get_route_cursor(self, mouse_x: int) -> int:
        value_rect = self.get_value_rect(len(self.fields) - 1)
        relative_x = mouse_x - value_rect.x - 5
        font = pygame.font.SysFont(Variables.font_family, Variables.font_size)
        for index in range(len(self.edit_text) + 1):
            current_width = font.size(self.edit_text[:index])[0]
            next_width = font.size(self.edit_text[:index + 1])[0] if index < len(self.edit_text) else current_width
            if relative_x < (current_width + next_width) / 2:
                return index
        return len(self.edit_text)

    def is_route_valid(self, route: str) -> bool:
        return all(
            waypoint.upper() in self.navigation_point_names
            for waypoint in route.split()
        )

    def finish_edit(self):
        self.editing_field = None
        self.error_message = ""
        pygame.key.stop_text_input()
