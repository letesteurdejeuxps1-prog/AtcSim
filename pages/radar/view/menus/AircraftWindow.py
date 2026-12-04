import pygame

from pages.radar.data.aircraft_data.Aircraft import Aircraft
from pages.radar.helpers.level_helper import format_level
from pages.radar.view.menus.GenericWindow import GenericWindow


class AircraftWindow(GenericWindow):
    row_height = 27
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
        ("Turn rate", "rate_of_turn_act", int, False),
        ("Requested turn rate", "rate_of_turn_req", int, True),
        ("Route", "route", str, True),
    )

    def __init__(self, pos_x: int, pos_y: int, width: int, height: int):
        super().__init__(pos_x, pos_y, width, height, "Aircraft")
        self.visible = False
        self.aircraft: Aircraft | None = None
        self.editing_field: str | None = None
        self.edit_text = ""
        self.error_message = ""

    def select_aircraft(self, aircraft: Aircraft):
        self.finish_edit()
        if self.aircraft is not None:
            self.aircraft.selected = False

        self.aircraft = aircraft
        aircraft.selected = True
        self.title = f"Aircraft - {aircraft.callsign}"
        self.editing_field = None
        self.error_message = ""
        self.open()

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
        return pygame.Rect(
            self.pos_x + 220,
            self.pos_y + self.title_bar_height + 7 + row * self.row_height,
            self.width - 235,
            self.row_height - 4,
        )

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        if not self.visible:
            return

        super().draw(surface, font)
        if self.aircraft is None:
            prompt = font.render("Select an aircraft on the radar.", True, (200, 200, 200))
            surface.blit(prompt, (self.pos_x + 14, self.pos_y + self.title_bar_height + 18))
            return

        for row, (label, attribute, _, editable) in enumerate(self.fields):
            y = self.pos_y + self.title_bar_height + 7 + row * self.row_height
            label_surface = font.render(label, True, (220, 220, 220))
            label_rect = pygame.Rect(self.pos_x + 10, y + 3, 200, self.row_height - 4)
            label_area = pygame.Rect(
                0,
                0,
                min(label_rect.width, label_surface.get_width()),
                label_surface.get_height(),
            )
            surface.blit(label_surface, label_rect.topleft, area=label_area)

            value_rect = self.get_value_rect(row)
            if editable:
                pygame.draw.rect(surface, (65, 65, 65), value_rect)
                pygame.draw.rect(
                    surface,
                    (255, 220, 100) if self.editing_field == attribute else (130, 130, 130),
                    value_rect,
                    1,
                )

            value = (
                self.edit_text
                if self.editing_field == attribute
                else self.get_display_value(attribute)
            )
            value_surface = font.render(value, True, (255, 255, 255))
            text_rect = value_surface.get_rect(midleft=(value_rect.x + 5, value_rect.centery))
            value_area = pygame.Rect(
                0,
                0,
                min(value_rect.width - 10, value_surface.get_width()),
                value_surface.get_height(),
            )
            surface.blit(value_surface, text_rect, area=value_area)

        if self.error_message:
            error_surface = font.render(self.error_message, True, (255, 120, 120))
            surface.blit(
                error_surface,
                (self.pos_x + 10, self.get_value_rect(len(self.fields) - 1).bottom + 4),
            )

        hint_surface = font.render("Click a value to edit; Enter applies; Esc cancels", True, (170, 170, 170))
        surface.blit(hint_surface, (self.pos_x + 10, self.pos_y + self.height - 20))

    def get_display_value(self, attribute: str) -> str:
        value = getattr(self.aircraft, attribute)
        if attribute in ("altitude_act", "altitude_req"):
            return format_level(value)
        return str(value)

    def mouse_down(self, mouse_pos: tuple[int, int]) -> bool:
        handled = super().mouse_down(mouse_pos)
        if not handled or self.aircraft is None:
            return handled

        for row, (_, attribute, _, editable) in enumerate(self.fields):
            if editable and self.get_value_rect(row).collidepoint(mouse_pos):
                self.editing_field = attribute
                self.edit_text = ""
                self.error_message = ""
                pygame.key.start_text_input()
                return True

        self.finish_edit()
        return True

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.editing_field is None:
            return False

        if event.type == pygame.TEXTINPUT:
            self.edit_text += event.text
            return True

        if event.type != pygame.KEYDOWN:
            return False

        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.save_edit()
        elif event.key == pygame.K_ESCAPE:
            self.finish_edit()
        elif event.key == pygame.K_BACKSPACE:
            self.edit_text = self.edit_text[:-1]
        elif event.key == pygame.K_DELETE or (
            event.key == pygame.K_a and event.mod & pygame.KMOD_CTRL
        ):
            self.edit_text = ""

        return True

    def save_edit(self):
        if self.aircraft is None or self.editing_field is None:
            return

        field = next(field for field in self.fields if field[1] == self.editing_field)
        label, attribute, value_type, _ = field
        try:
            value = value_type(self.edit_text.strip())
            if attribute == "heading_req" and not 0 <= value <= 360:
                raise ValueError
            if attribute in ("ias_req", "rate_of_turn_req") and value < 0:
                raise ValueError
        except ValueError:
            self.error_message = f"Enter a valid {label.lower()} value"
            return

        setattr(self.aircraft, attribute, value)
        self.finish_edit()

    def finish_edit(self):
        self.editing_field = None
        self.error_message = ""
        pygame.key.stop_text_input()
