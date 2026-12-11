import re
from typing import Callable

import pygame

from pages.radar.data.aircraft_data.Aircraft import Aircraft
from pages.radar.data.aircraft_data.ConditionalClearance import ConditionalClearance
from pages.radar.helpers.level_helper import parse_level_input
from pages.radar.helpers.command_helper import apply_commands
from pages.radar.view.menus.GenericWindow import GenericWindow


class CommandWindow(GenericWindow):
    command_pattern = re.compile(r"^([→←↓↑*/])([A-Z0-9]+(?:,[0-9]+)?)$")

    def __init__(
            self,
            pos_x: int,
            pos_y: int,
            width: int,
            height: int,
            get_selected_aircraft: Callable[[], Aircraft | None],
            navigation_points: set[str],
            get_simulation_time: Callable[[], float] | None = None,
    ):
        super().__init__(pos_x, pos_y, width, height, "Commands")
        self.visible = False
        self.get_selected_aircraft = get_selected_aircraft
        self.get_simulation_time = get_simulation_time or (lambda: 9 * 60 * 60)
        self.navigation_points = {point.upper() for point in navigation_points}
        self.command_text = ""
        self.cursor = 0
        self.editing = False
        self.error_message = ""
        self.suppress_text_input = ""
        self.input_rect = pygame.Rect(pos_x + 12, pos_y + 112, width - 24, 34)

    def update_rect(self):
        super().update_rect()
        self.input_rect.topleft = (self.pos_x + 12, self.pos_y + 112)
        self.input_rect.width = self.width - 24

    def set_navigation_points(self, point_names: set[str]):
        self.navigation_points = {point.upper() for point in point_names}

    def close(self, args=None):
        self.blur_input()
        super().close(args)

    def blur_input(self):
        self.editing = False
        pygame.key.stop_text_input()

    def open(self):
        super().open()
        self.editing = True
        self.cursor = len(self.command_text)
        pygame.key.start_text_input()

    def prepare_for_aircraft_selection(self):
        if not self.visible:
            return

        self.command_text = ""
        self.cursor = 0
        self.error_message = ""
        self.suppress_text_input = ""
        self.editing = True
        pygame.key.start_text_input()

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        if not self.visible:
            return

        super().draw(surface, font)
        aircraft = self.get_selected_aircraft()
        callsign = aircraft.callsign if aircraft is not None else "No aircraft selected"
        surface.blit(
            font.render(callsign, True, (255, 255, 255)),
            (self.pos_x + 12, self.pos_y + 38),
        )

        preview = f"Command: {self.command_text}"
        preview_color = (255, 100, 100) if self.command_text and self.error_message else (190, 190, 190)
        surface.blit(
            font.render(preview, True, preview_color),
            (self.pos_x + 12, self.pos_y + 72),
        )

        pygame.draw.rect(surface, (65, 65, 65), self.input_rect)
        pygame.draw.rect(
            surface,
            (255, 220, 100) if self.editing else (130, 130, 130),
            self.input_rect,
            1,
        )
        input_text = font.render(self.command_text, True, (255, 255, 255))
        text_x = self.input_rect.x + 6
        available_width = max(0, self.input_rect.width - 12)
        visible_start = self.get_visible_start(font, available_width)
        visible_text = self.command_text[visible_start:]
        visible_surface = font.render(visible_text, True, (255, 255, 255))
        surface.blit(
            visible_surface,
            (text_x, self.input_rect.y + 8),
            area=pygame.Rect(0, 0, available_width, visible_surface.get_height()),
        )
        if self.editing:
            cursor_x = text_x + font.size(self.command_text[visible_start:self.cursor])[0]
            cursor_x = min(cursor_x, self.input_rect.right - 5)
            pygame.draw.line(
                surface,
                (255, 255, 255),
                (cursor_x, self.input_rect.y + 5),
                (cursor_x, self.input_rect.bottom - 5),
            )

        if self.error_message:
            surface.blit(
                font.render(self.error_message, True, (255, 100, 100)),
                (self.pos_x + 12, self.input_rect.bottom + 8),
            )

    def mouse_down(self, mouse_pos: tuple[int, int]) -> bool:
        handled = super().mouse_down(mouse_pos)
        if not handled:
            return False

        if self.input_rect.collidepoint(mouse_pos):
            self.editing = True
            pygame.key.start_text_input()
            self.cursor = self.get_cursor_at(mouse_pos[0])
        else:
            self.blur_input()
        return True

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.visible or not self.editing:
            return False

        if event.type == pygame.TEXTINPUT:
            if self.suppress_text_input and event.text == self.suppress_text_input:
                self.suppress_text_input = ""
                return True
            self.suppress_text_input = ""
            self.command_text = (
                self.command_text[:self.cursor]
                + event.text
                + self.command_text[self.cursor:]
            )
            self.cursor += len(event.text)
            self.error_message = ""
            return True

        if event.type != pygame.KEYDOWN:
            return False

        self.suppress_text_input = ""
        keypad_keys = {
            pygame.K_KP8: ("↑", "8"),
            pygame.K_KP2: ("↓", "2"),
            pygame.K_KP4: ("←", "4"),
            pygame.K_KP6: ("→", "6"),
        }
        if event.key in keypad_keys:
            arrow, digit = keypad_keys[event.key]
            if self.cursor == 0 or self.command_text[self.cursor - 1].isspace():
                self.insert_text(arrow)
                self.suppress_text_input = digit
        elif event.key == pygame.K_KP5 and self.handle_conditional_key():
            self.suppress_text_input = "5"
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if self.execute_command():
                self.command_text = ""
                self.cursor = 0
                self.suppress_text_input = ""
                self.editing = True
                pygame.key.start_text_input()
        elif event.key == pygame.K_BACKSPACE:
            if self.cursor > 0:
                self.command_text = (
                    self.command_text[:self.cursor - 1]
                    + self.command_text[self.cursor:]
                )
                self.cursor -= 1
            self.error_message = ""
        elif event.key == pygame.K_DELETE:
            if self.cursor < len(self.command_text):
                self.command_text = (
                    self.command_text[:self.cursor]
                    + self.command_text[self.cursor + 1:]
                )
            self.error_message = ""
        elif event.key == pygame.K_LEFT:
            self.cursor = max(0, self.cursor - 1)
        elif event.key == pygame.K_RIGHT:
            self.cursor = min(len(self.command_text), self.cursor + 1)
        elif event.key == pygame.K_HOME:
            self.cursor = 0
        elif event.key == pygame.K_END:
            self.cursor = len(self.command_text)
        elif event.key == pygame.K_ESCAPE:
            self.editing = False
            pygame.key.stop_text_input()
        return True

    def insert_text(self, text: str):
        self.command_text = (
            self.command_text[:self.cursor]
            + text
            + self.command_text[self.cursor:]
        )
        self.cursor += len(text)
        self.error_message = ""

    def handle_conditional_key(self) -> bool:
        token_start = self.command_text.rfind(" ", 0, self.cursor) + 1
        token_end = self.command_text.find(" ", self.cursor)
        if token_end < 0:
            token_end = len(self.command_text)
        token = self.command_text[token_start:token_end]

        if self.cursor == token_start:
            self.insert_text("@")
            return True

        if not token.startswith("@") or self.cursor != token_end or token.startswith("@T"):
            return False

        aircraft = self.get_selected_aircraft()
        if aircraft is None:
            return False
        route_points = aircraft.nav_waypoint_names or aircraft.route.split()
        if not route_points:
            return True

        names = [name.upper() for name in route_points]
        current = token[1:].upper()
        next_index = (names.index(current) + 1) % len(names) if current in names else 0
        replacement = f"@{route_points[next_index].upper()}"
        self.command_text = (
            self.command_text[:token_start]
            + replacement
            + self.command_text[token_end:]
        )
        self.cursor = token_start + len(replacement)
        self.error_message = ""
        return True

    def get_cursor_at(self, mouse_x: int) -> int:
        font = pygame.font.SysFont("consolas", 14)
        available_width = max(0, self.input_rect.width - 12)
        visible_start = self.get_visible_start(font, available_width)
        relative_x = mouse_x - self.input_rect.x - 6
        for index in range(visible_start, len(self.command_text) + 1):
            current_width = font.size(self.command_text[visible_start:index])[0]
            next_width = (
                font.size(self.command_text[visible_start:index + 1])[0]
                if index < len(self.command_text)
                else current_width
            )
            if relative_x < (current_width + next_width) / 2:
                return index
        return len(self.command_text)

    def get_visible_start(self, font: pygame.font.Font, available_width: int) -> int:
        start = 0
        while (
            start < self.cursor
            and font.size(self.command_text[start:self.cursor])[0] > available_width
        ):
            start += 1
        return start

    def parse_command(self, command: str) -> tuple[str, str, int | None]:
        match = self.command_pattern.fullmatch(command.upper())
        if match is None:
            raise ValueError(f"Invalid command: {command}")

        operator, argument = match.groups()
        if operator == "*":
            if argument.isdigit():
                heading = int(argument)
                if not 0 <= heading <= 360:
                    raise ValueError(f"Invalid heading: {argument}")
                return "heading", str(heading), None
            if argument not in self.navigation_points:
                raise ValueError(f"Unknown point: {argument}")
            return "direct", argument, None

        if operator == "/":
            if "," in argument:
                raise ValueError("Speed command does not accept a turn rate")
            return "speed", str(self.parse_nonnegative_int(argument)), None

        parts = argument.split(",")
        value = self.parse_nonnegative_int(parts[0])
        rate = self.parse_nonnegative_int(parts[1]) if len(parts) == 2 else None
        if len(parts) > 2:
            raise ValueError(f"Invalid command: {command}")

        if operator in ("→", "←"):
            if value > 360:
                raise ValueError(f"Invalid heading: {value}")
            return ("right" if operator == "→" else "left"), str(value), rate
        if operator == "↑":
            if rate is not None:
                raise ValueError("Climb command does not accept a vertical speed")
            return "altitude", str(value), None
        return "descend", str(value), rate

    @staticmethod
    def parse_nonnegative_int(value: str) -> int:
        if not value.isdigit():
            raise ValueError(f"Expected a number, got: {value}")
        return int(value)

    def execute_command(self) -> bool:
        aircraft = self.get_selected_aircraft()
        if aircraft is None:
            self.error_message = "Select an aircraft first"
            return False

        try:
            tokens = self.command_text.split()
            if not tokens:
                raise ValueError("Enter a command")
            if tokens[0].startswith("@"):
                clearance = self.parse_conditional_clearance(tokens)
                aircraft.conditional_clearances.append(clearance)
                self.error_message = ""
                return True
            commands = [self.parse_command(command) for command in tokens]
        except ValueError as error:
            self.error_message = str(error)
            return False

        apply_commands(aircraft, commands)

        self.error_message = ""
        return True

    def parse_conditional_clearance(self, tokens: list[str]) -> ConditionalClearance:
        trigger = tokens[0].upper()
        action_tokens = tokens[1:]
        if action_tokens and action_tokens[0] == "=>":
            action_tokens = action_tokens[1:]
        if not action_tokens or "=>" in action_tokens:
            raise ValueError("Conditional clearance needs commands after its trigger")

        time_match = re.fullmatch(r"@T([0-9]{4})", trigger)
        level_match = re.fullmatch(r"@L([0-9]+)", trigger)
        if time_match is not None:
            time_text = time_match.group(1)
            if int(time_text[:2]) > 23 or int(time_text[2:]) > 59:
                raise ValueError(f"Invalid conditional time: {trigger}")
            hour, minute = int(time_text[:2]), int(time_text[2:])
            time_of_day = hour * 3600 + minute * 60
            now = self.get_simulation_time()
            day_start = int(now // (24 * 3600)) * 24 * 3600
            trigger_time = day_start + time_of_day
            if trigger_time < now:
                trigger_time += 24 * 3600
            trigger_type = "time"
            trigger_value: str | int = trigger_time
        elif level_match is not None:
            level_text = level_match.group(1)
            trigger_type = "level"
            trigger_value = parse_level_input(level_text)
        else:
            point = trigger[1:]
            if not point or point not in self.navigation_points:
                raise ValueError(f"Unknown conditional route point: {point}")
            trigger_type = "route"
            trigger_value = point

        commands = [self.parse_command(command) for command in action_tokens]
        return ConditionalClearance(
            trigger_type,
            trigger_value,
            trigger,
            commands,
            " ".join(action_tokens),
        )
