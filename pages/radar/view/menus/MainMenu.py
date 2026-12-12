import pygame

from pages.Variables import Variables
from pages.radar.view.menus.ClickableButton import ClickableButton
from pages.radar.view.menus.GenericButton import GenericButton


class MainMenu:
    max_height = Variables.menu_max_height

    def __init__(
            self,
            width: int,
            set_prl_length_callback,
            set_label_mode_callback,
            toggle_trails_callback,
            open_aircraft_callback,
            open_aerodrome_callback,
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
        self.open_aerodrome_callback = open_aerodrome_callback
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
        self.padding_top = Variables.menu_padding_top
        self.padding_bottom = Variables.menu_padding_bottom
        self.padding_left = Variables.menu_padding_left
        self.padding_right = Variables.menu_padding_right
        self.width = width
        self.height = Variables.menu_height

        # Colors
        self.bg_color = Variables.menu_background
        self.margin_bottom_color = Variables.button_border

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
        button_height = Variables.menu_button_height
        button_x_pos = self.padding_left
        button_y_pos = Variables.menu_button_y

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

            button.selected = Variables.menu_selected_by_default.get(txt, False)

            self.button_list.append(button)
            if txt in ("Aircraft", "AD", "CMD", "COND", "INFO", "BRIGHT", "QDM"):
                self.window_buttons[txt] = button
            button_x_pos += button.width + self.padding_right

    def resize(self, width: int):
        self.width = width
        self.rect.width = width
        x = Variables.menu_initial_x
        groups = Variables.menu_button_groups
        group_index = 0
        previous_group = groups[group_index]
        for button in self.button_list:
            if button.txt not in previous_group:
                group_index += 1
                previous_group = groups[group_index]
                x += Variables.menu_group_gap
            button.pos_x = int(x)
            button.rect.x = button.pos_x
            x += button.width + Variables.menu_button_gap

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
                Variables.menu_button_widths["A"],
                self.button_action_toggle_mode_a_display,
                None
            ),
            (
                "S",
                ClickableButton,
                Variables.menu_button_widths["S"],
                self.button_action_toggle_mode_s_display,
                None
            ),
            (
                "V",
                ClickableButton,
                Variables.menu_button_widths["V"],
                self.button_action_toggle_mode_v_display,
                None
            ),
            (
                "Aircraft",
                ClickableButton,
                Variables.menu_button_widths["Aircraft"],
                self.button_action_toggle_window,
                "Aircraft"
            ),
            (
                "AD",
                ClickableButton,
                Variables.menu_button_widths["AD"],
                self.button_action_toggle_window,
                "AD"
            ),
            (
                "Meteo",
                GenericButton,
                Variables.menu_button_widths["Meteo"],
                self.open_meteo_callback,
                None
            ),
            (
                "CMD",
                ClickableButton,
                Variables.menu_button_widths["CMD"],
                self.button_action_toggle_window,
                "CMD"
            ),
            (
                "INFO",
                ClickableButton,
                Variables.menu_button_widths["INFO"],
                self.button_action_toggle_window,
                "INFO"
            ),
            (
                "COND",
                ClickableButton,
                Variables.menu_button_widths["COND"],
                self.button_action_toggle_window,
                "COND"
            ),
            (
                "BRIGHT",
                ClickableButton,
                Variables.menu_button_widths["BRIGHT"],
                self.button_action_toggle_window,
                "BRIGHT"
            ),
            (
                "QDM",
                ClickableButton,
                Variables.menu_button_widths["QDM"],
                self.button_action_toggle_qdm,
                None
            ),
            (
                "0",
                GenericButton,
                Variables.menu_button_widths["0"],
                self.button_action_set_prl_length,
                Variables.menu_prl_seconds["0"]
            ),
            (
                "0.5",
                GenericButton,
                Variables.menu_button_widths["0.5"],
                self.button_action_set_prl_length,
                Variables.menu_prl_seconds["0.5"]
            ),
            (
                "1",
                GenericButton,
                Variables.menu_button_widths["1"],
                self.button_action_set_prl_length,
                Variables.menu_prl_seconds["1"]
            ),
            (
                "2",
                GenericButton,
                Variables.menu_button_widths["2"],
                self.button_action_set_prl_length,
                Variables.menu_prl_seconds["2"]
            ),
            (
                "3",
                GenericButton,
                Variables.menu_button_widths["3"],
                self.button_action_set_prl_length,
                Variables.menu_prl_seconds["3"]
            ),
            (
                "4",
                GenericButton,
                Variables.menu_button_widths["4"],
                self.button_action_set_prl_length,
                Variables.menu_prl_seconds["4"]
            ),
            (
                "5",
                GenericButton,
                Variables.menu_button_widths["5"],
                self.button_action_set_prl_length,
                Variables.menu_prl_seconds["5"]
            ),
            (
                "10",
                GenericButton,
                Variables.menu_button_widths["10"],
                self.button_action_set_prl_length,
                Variables.menu_prl_seconds["10"]
            ),
            (
                "Dots",
                ClickableButton,
                Variables.menu_button_widths["Dots"],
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
            else self.open_aerodrome_callback
            if window_name == "AD"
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
