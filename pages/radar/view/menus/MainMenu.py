import pygame

from pages.radar.view.menus.ClickableButton import ClickableButton
from pages.radar.view.menus.GenericButton import GenericButton


class MainMenu:
    max_height = 150

    def __init__(
            self,
            width: int,
            set_prl_length_callback,
            set_label_mode_callback,
            toggle_trails_callback,
            open_aircraft_callback,
            open_meteo_callback,
            open_command_callback,
            open_bright_callback,
            toggle_qdm_callback,
            open_info_callback,
            open_conditional_callback,
    ):
        self.set_prl_length_callback = set_prl_length_callback
        self.set_label_mode_callback = set_label_mode_callback
        self.toggle_trails_callback = toggle_trails_callback
        self.open_aircraft_callback = open_aircraft_callback
        self.open_meteo_callback = open_meteo_callback
        self.open_command_callback = open_command_callback
        self.open_bright_callback = open_bright_callback
        self.toggle_qdm_callback = toggle_qdm_callback
        self.open_info_callback = open_info_callback
        self.open_conditional_callback = open_conditional_callback
        self.window_buttons = {}
        # Positions
        self.pos_x = 0
        self.pos_y = 0

        # Draw data
        self.padding_top = 10
        self.padding_bottom = 10
        self.padding_left = 25
        self.padding_right = 25
        self.width = width
        self.height = 50

        # Colors
        self.bg_color = (50, 50, 50)
        self.margin_bottom_color = (255, 255, 255)

        # Content
        self.button_list = []
        # TODO : Change following function between populate_button_list_display_flex or populate_button_list to set the menu layout
        self.populate_button_list()

        # Object
        self.rect = pygame.Rect(
            self.pos_x,
            self.pos_y,
            self.width,
            self.height
        )
        self.resize(width)

    def populate_button_list(self):
        button_height = self.height - self.padding_top - self.padding_bottom
        button_x_pos = self.padding_left
        button_y_pos = self.padding_top

        self.button_list = []

        for txt, button_class, width, action, arguments in self.get_buttons_list():
            button = button_class(
                button_x_pos,
                button_y_pos,
                txt,
                width,
                button_height,
                action,
                arguments
            )

            button.selected = {
                "A": False,
                "S": True,
                "V": False,
                "Dots": True,
            }.get(txt, False)

            self.button_list.append(button)
            if txt in ("Aircraft", "CMD", "COND", "INFO", "BRIGHT", "QDM"):
                self.window_buttons[txt] = button
            button_x_pos += button.width + self.padding_right

    def resize(self, width: int):
        self.width = width
        self.rect.width = width
        x = 10
        groups = (
            {"A", "S", "V"},
            {"Aircraft", "Meteo", "CMD", "COND", "INFO"},
            {"BRIGHT", "QDM"},
            {"0", "0.5", "1", "2", "3", "4", "5", "10", "Dots"},
        )
        group_index = 0
        previous_group = groups[group_index]
        for button in self.button_list:
            if button.txt not in previous_group:
                group_index += 1
                previous_group = groups[group_index]
                x += 12
            button.pos_x = int(x)
            button.rect.x = button.pos_x
            x += button.width + 1

    def populate_button_list_display_flex(self):
        button_height = self.height - self.padding_top - self.padding_bottom

        button_definitions = self.get_buttons_list()

        self.button_list = []

        # Create the actual button objects
        for txt, button_class, width, action, arguments in button_definitions:
            button = button_class(
                0,
                self.padding_top,
                txt,
                width,
                button_height,
                action,
                arguments
            )

            self.button_list.append(button)

        # Calculate total width occupied by buttons
        total_button_width = sum(
            button.width
            for button in self.button_list
        )

        # Remaining space available for gaps
        available_width = (
                self.width
                - self.padding_left
                - self.padding_right
                - total_button_width
        )

        # Number of gaps between buttons
        number_of_gaps = len(self.button_list) - 1

        if number_of_gaps > 0:
            spacing = available_width / number_of_gaps
        else:
            spacing = 0

        # Position buttons
        x = self.padding_left

        for button in self.button_list:
            button.pos_x = int(x)
            button.rect.x = button.pos_x

            x += button.width + spacing

    def update_mouse(self, mouse_pos: tuple[int, int]):
        for button in self.button_list:
            button.update_hover(mouse_pos)

    def mouse_down(self, mouse_pos: tuple[int, int]):
        for button in self.button_list:
            button.mouse_down(mouse_pos)

    def mouse_up(self, mouse_pos: tuple[int, int]):
        for button in self.button_list:
            button.mouse_up(mouse_pos)

    # Button actions
    def get_buttons_list(self):
        return [
            (
                "A",
                ClickableButton,
                32,
                self.button_action_toggle_mode_a_display,
                None
            ),
            (
                "S",
                ClickableButton,
                32,
                self.button_action_toggle_mode_s_display,
                None
            ),
            (
                "V",
                ClickableButton,
                32,
                self.button_action_toggle_mode_v_display,
                None
            ),
            (
                "Aircraft",
                ClickableButton,
                60,
                self.button_action_toggle_window,
                "Aircraft"
            ),
            (
                "Meteo",
                GenericButton,
                48,
                self.open_meteo_callback,
                None
            ),
            (
                "CMD",
                ClickableButton,
                32,
                self.button_action_toggle_window,
                "CMD"
            ),
            (
                "INFO",
                ClickableButton,
                36,
                self.button_action_toggle_window,
                "INFO"
            ),
            (
                "COND",
                ClickableButton,
                42,
                self.button_action_toggle_window,
                "COND"
            ),
            (
                "BRIGHT",
                ClickableButton,
                50,
                self.button_action_toggle_window,
                "BRIGHT"
            ),
            (
                "QDM",
                ClickableButton,
                34,
                self.button_action_toggle_qdm,
                None
            ),
            (
                "0",
                GenericButton,
                27,
                self.button_action_set_prl_length,
                0
            ),
            (
                "0.5",
                GenericButton,
                27,
                self.button_action_set_prl_length,
                30
            ),
            (
                "1",
                GenericButton,
                27,
                self.button_action_set_prl_length,
                60
            ),
            (
                "2",
                GenericButton,
                27,
                self.button_action_set_prl_length,
                120
            ),
            (
                "3",
                GenericButton,
                27,
                self.button_action_set_prl_length,
                180
            ),
            (
                "4",
                GenericButton,
                27,
                self.button_action_set_prl_length,
                240
            ),
            (
                "5",
                GenericButton,
                27,
                self.button_action_set_prl_length,
                300
            ),
            (
                "10",
                GenericButton,
                27,
                self.button_action_set_prl_length,
                600
            ),
            (
                "Dots",
                ClickableButton,
                50,
                self.button_action_toggle_trails_line,
                None
            ),
        ]

    def button_action_toggle_mode_a_display(self, args=None):
        self.set_label_mode_callback('A')

    def button_action_toggle_mode_s_display(self, args=None):
        self.set_label_mode_callback('S')

    def button_action_toggle_mode_v_display(self, args=None):
        self.set_label_mode_callback('V')

    def button_action_toggle_trails_line(self, args=None):
        self.toggle_trails_callback()

    def button_action_toggle_window(self, window_name: str):
        button = self.window_buttons[window_name]
        callback = (
            self.open_aircraft_callback
            if window_name == "Aircraft"
            else self.open_command_callback
            if window_name == "CMD"
            else self.open_info_callback
            if window_name == "INFO"
            else self.open_conditional_callback
            if window_name == "COND"
            else self.open_bright_callback
        )
        callback(button.selected)

    def set_window_button_selected(self, window_name: str, selected: bool):
        self.window_buttons[window_name].selected = selected

    def button_action_toggle_qdm(self, args=None):
        self.toggle_qdm_callback(self.window_buttons["QDM"].selected)

    def button_action_set_prl_length(self, amount: int = 0):
        self.set_prl_length_callback(amount)
