class Variables:
    """Application defaults and presentation settings.

    Keep tunable defaults here so a future options menu can read and update the
    same values used by the simulator. Shared settings are class attributes;
    runtime state (such as the current window dimensions) lives on the instance.
    """

    # Display defaults. Width/height are updated whenever the window is resized.
    display_width: int = 1920
    display_height: int = 1080
    display_width_half: int = 0
    display_height_half: int = 0
    display_fps: int = 60
    game_caption: str = "Radar"
    initial_window_width: int = 1280
    initial_window_height: int = 800
    minimum_window_width: int = 1024
    minimum_window_height: int = 600
    fullscreen_key: str = "F11"
    quit_key: str = "q"

    # Simulation timing. Route ETAs and timed conditional clearances use this
    # clock; it advances in real time from the configured start time.
    radar_refresh_rate_in_ms: int = 3000
    initial_simulation_hour: int = 9
    initial_simulation_minute: int = 0
    initial_simulation_second: int = 0

    # Shared aviation display settings. Altitudes are stored in feet.
    transition_level_fl: int = 55
    default_climb_rate_fpm: int = 1500
    default_turn_rate_dps: float = 3.0
    # IAS accelerates/decelerates at this many knots per simulation second.
    aircraft_speed_change_rate_knots_per_second: float = 1.0
    # Vertical acceleration/deceleration in feet per minute per second.
    aircraft_climb_acceleration_fpm_per_second: float = 100.0
    aircraft_climb_deceleration_fpm_per_second: float = 100.0
    default_prl_length_seconds: int = 60
    default_airspace_zoom: int = 1
    default_airspace_file: str = "ESSH.json"
    airspace_folder: str = "airspaces"

    # Fonts and shared drawing defaults.
    font_family: str = "consolas"
    font_size: int = 14
    menu_font_min_size: int = 8
    radar_icon_folder: str = "pages/radar/medias"
    radar_icon_extension: str = ".png"
    radar_point_icon_color: str = "W"
    radar_point_label_offset_y: int = 2
    radar_line_width: int = 2
    screen_line_width: int = 1
    radar_rect_border_width: int = 1
    radar_default_point_icon: str = "UNKNOWN"
    radar_show_point_names: bool = True
    radar_show_navaid_names: bool = True

    # Core palette: RGB tuples, except label_background_rgba which includes
    # alpha and is composited over the radar.
    color_black: tuple[int, int, int] = (0, 0, 0)
    color_white: tuple[int, int, int] = (255, 255, 255)
    color_default_text: tuple[int, int, int] = (200, 200, 200)
    color_bright: tuple[int, int, int] = (45, 250, 250)
    color_error: tuple[int, int, int] = (255, 70, 70)
    color_error_text: tuple[int, int, int] = (255, 100, 100)
    color_error_detail: tuple[int, int, int] = (255, 120, 120)
    color_label_selected: tuple[int, int, int] = (255, 220, 100)
    color_editing: tuple[int, int, int] = (255, 220, 100)
    color_text_secondary: tuple[int, int, int] = (190, 190, 190)
    color_text_light: tuple[int, int, int] = (220, 220, 220)
    color_text_muted: tuple[int, int, int] = (170, 170, 170)
    color_text_dim: tuple[int, int, int] = (150, 150, 150)
    color_label_hover: tuple[int, int, int] = (70, 70, 120)
    color_label_background_rgba: tuple[int, int, int, int] = (90, 90, 90, 170)
    color_field_background: tuple[int, int, int] = (65, 65, 65)
    color_field_border: tuple[int, int, int] = (130, 130, 130)
    color_radar_background: tuple[int, int, int] = (0, 0, 0)

    # Airspace and navigation drawing colors.
    color_airspace: tuple[int, int, int] = (155, 155, 155)
    color_restricted_airspace: tuple[int, int, int] = (255, 60, 60)
    color_ctr: tuple[int, int, int] = (100, 180, 255)
    color_runway: tuple[int, int, int] = (230, 230, 230)
    color_route: tuple[int, int, int] = (255, 190, 70)
    color_qdm: tuple[int, int, int] = (0, 255, 255)
    color_qdm_text_background: tuple[int, int, int] = (0, 0, 0)
    color_aircraft: tuple[int, int, int] = (255, 255, 255)

    # Radar object dimensions use screen pixels unless noted otherwise.
    aircraft_body_width: int = 10
    aircraft_body_height: int = 10
    aircraft_history_dot_radius: int = 2
    aircraft_history_dot_count: int = 10
    aircraft_history_color: tuple[int, int, int] = (255, 255, 255)
    aircraft_prl_color: tuple[int, int, int] = (255, 255, 255)
    aircraft_initial_altitude_ft: int = 0
    aircraft_initial_ias_knots: int = 0
    aircraft_initial_callsign: str = ""
    aircraft_initial_type: str = ""
    aircraft_initial_wake_category: str = ""
    aircraft_initial_squawk: str = ""
    aircraft_initial_position_x: float = 0.0
    aircraft_initial_position_y: float = 0.0
    aircraft_initial_heading: int = 0
    aircraft_initial_route: str = ""
    aircraft_initial_nav_mode: str = "HDG"
    aircraft_initial_vertical_speed_fpm: int = 0
    aircraft_initial_acceleration_gradient: int = 0
    label_speed_unit: str = "Kts"
    label_vertical_speed_unit: str = "ft/min"
    label_velocity_separator: str = " | "

    # Random pilot-response delay applied to each queued command, in seconds.
    pilot_command_delay_min_seconds: float = 0.5
    pilot_command_delay_max_seconds: float = 3.0

    # Wind direction is meteorological "from" direction, clockwise from north.
    # The wind vector is applied to aircraft movement and ground-speed display.
    wind_direction_from_degrees: float = 60.0
    wind_speed_knots: float = 8.0

    # ISA constants used to estimate true airspeed from indicated airspeed.
    feet_to_meters: float = 0.3048
    isa_sea_level_temperature_kelvin: float = 288.15
    isa_troposphere_lapse_rate_kelvin_per_meter: float = 0.0065
    isa_troposphere_top_meters: float = 11000.0
    isa_troposphere_temperature_ratio_exponent: float = 5.25588
    isa_troposphere_pressure_ratio_exponent: float = 4.25588
    isa_troposphere_top_temperature_kelvin: float = 216.65
    isa_gravity_meters_per_second_squared: float = 9.80665
    isa_air_gas_constant_joules_per_kg_kelvin: float = 287.05
    air_density_ratio_minimum: float = 0.000001

    # Label layout in pixels (label offsets are world coordinates).
    label_initial_offset_x: int = 20
    label_initial_offset_y: int = 20
    label_line_height: int = 16
    label_field_buffer: int = 5
    label_field_padding_x: int = 3
    label_field_padding_y: int = 1
    label_border_padding: int = 7
    label_leader_line_width: int = 1
    label_background_enabled: bool = True
    label_selection_border_width: int = 2

    # Camera behavior.
    camera_initial_zoom: float = 10
    camera_min_zoom: float = 0.1
    camera_max_zoom: float = 500
    camera_zoom_in_factor: float = 1.1
    camera_zoom_out_factor: float = 0.9

    # Shared menu geometry and screen-space placement.
    menu_height: int = 50
    menu_max_height: int = 150
    menu_padding_top: int = 10
    menu_padding_bottom: int = 10
    menu_padding_left: int = 25
    menu_padding_right: int = 25
    menu_button_y: int = 10
    menu_button_height: int = 30
    menu_initial_x: int = 10
    menu_button_gap: int = 1
    menu_group_gap: int = 12
    menu_clock_right_offset: int = 245
    menu_clock_width: int = 110
    menu_transition_right_offset: int = 125
    menu_transition_width: int = 110
    menu_status_top: int = 10
    menu_status_height: int = 30
    menu_status_border_width: int = 2
    menu_button_border_width: int = 3
    menu_text_horizontal_padding: int = 8
    menu_background: tuple[int, int, int] = (50, 50, 50)
    menu_status_background: tuple[int, int, int] = (70, 70, 70)

    # Main toolbar button widths, in the same order as the toolbar definitions.
    menu_button_widths: dict[str, int] = {
        "A": 32,
        "S": 32,
        "V": 32,
        "Aircraft": 60,
        "AD": 34,
        "Meteo": 48,
        "CMD": 32,
        "INFO": 36,
        "COND": 42,
        "BRIGHT": 50,
        "QDM": 34,
        "0": 27,
        "0.5": 27,
        "1": 27,
        "2": 27,
        "3": 27,
        "4": 27,
        "5": 27,
        "10": 27,
        "Dots": 50,
    }
    menu_button_groups: tuple[set[str], ...] = (
        {"A", "S", "V"},
        {"Aircraft", "AD", "Meteo", "CMD", "COND", "INFO"},
        {"BRIGHT", "QDM"},
        {"0", "0.5", "1", "2", "3", "4", "5", "10", "Dots"},
    )
    menu_selected_by_default: dict[str, bool] = {
        "A": False,
        "S": True,
        "V": False,
        "Dots": True,
    }
    menu_prl_seconds: dict[str, int] = {
        "0": 0,
        "0.5": 30,
        "1": 60,
        "2": 120,
        "3": 180,
        "4": 240,
        "5": 300,
        "10": 600,
    }

    # Generic button palette.
    button_background: tuple[int, int, int] = (100, 100, 100)
    button_hover_background: tuple[int, int, int] = (130, 130, 130)
    button_pressed_background: tuple[int, int, int] = (70, 70, 70)
    button_border: tuple[int, int, int] = (255, 255, 255)
    button_hover_border: tuple[int, int, int] = (255, 255, 0)
    button_selected_background: tuple[int, int, int] = (60, 120, 60)
    button_selected_hover_background: tuple[int, int, int] = (80, 150, 80)
    button_selected_pressed_background: tuple[int, int, int] = (40, 90, 40)

    # Generic windows: shared theme and title-bar controls.
    window_title_bar_height: int = 25
    window_close_button_width: int = 25
    window_background: tuple[int, int, int] = (40, 40, 40)
    window_title_background: tuple[int, int, int] = (60, 60, 60)
    window_border: tuple[int, int, int] = (255, 255, 255)
    window_title_color: tuple[int, int, int] = (255, 255, 255)
    window_border_width: int = 2
    window_title_text_left: int = 8
    window_button_border_width: int = 2
    window_close_button_text: str = "X"

    # Window geometry uses screen pixels, ordered as (x, y, width, height).
    aircraft_window_geometry: tuple[int, int, int, int] = (20, 70, 460, 500)
    aerodrome_window_geometry: tuple[int, int, int, int] = (500, 70, 380, 340)
    meteo_window_geometry: tuple[int, int, int, int] = (500, 70, 300, 150)
    command_window_geometry: tuple[int, int, int, int] = (500, 240, 500, 190)
    bright_window_geometry: tuple[int, int] = (1040, 60)
    bright_window_size: tuple[int, int] = (220, 400)
    info_window_geometry: tuple[int, int, int, int] = (500, 450, 500, 90)
    conditional_window_geometry: tuple[int, int, int, int] = (520, 550, 420, 220)

    # Aircraft-details window controls and layout.
    aircraft_window_row_height: int = 27
    aircraft_window_value_left: int = 220
    aircraft_window_label_left: int = 10
    aircraft_window_label_width: int = 200
    aircraft_window_label_top_inset: int = 3
    aircraft_window_row_bottom_inset: int = 4
    aircraft_window_value_text_inset: int = 5
    aircraft_window_value_text_width_inset: int = 10
    aircraft_window_cursor_vertical_inset: int = 4
    aircraft_window_cursor_width: int = 1
    aircraft_window_error_gap: int = 4
    aircraft_window_value_right_margin: int = 235
    aircraft_window_header_y: int = 43
    aircraft_window_navigation_modes: tuple[str, ...] = ("NAV", "HDG", "APP")
    aircraft_window_navigation_button_size: tuple[int, int] = (55, 24)
    aircraft_window_navigation_button_x: int = 10
    aircraft_window_navigation_button_y: int = 8
    aircraft_window_navigation_button_step_x: int = 62
    aircraft_window_fix_button_size: tuple[int, int] = (45, 23)
    aircraft_window_fix_button_right_margin: int = 58
    aircraft_window_fix_row: int = 11
    aircraft_window_hint_bottom: int = 20
    aircraft_window_no_selection_text: str = "Select an aircraft on the radar."
    aircraft_window_navigation_title: str = "Navigation"
    aircraft_window_edit_hint: str = "Click a value to edit; Enter applies; Esc cancels"

    # Aerodrome/runway window layout. The list scrolls if it exceeds the window.
    aerodrome_window_title: str = "Aerodromes"
    aerodrome_window_row_height: int = 28
    aerodrome_window_content_top: int = 8
    aerodrome_window_content_bottom: int = 8
    aerodrome_window_horizontal_margin: int = 12
    aerodrome_window_switch_button_width: int = 64
    aerodrome_window_switch_button_height: int = 22
    aerodrome_window_switch_button_text: str = "SWITCH"
    aerodrome_window_runway_prefix: str = "RWY "
    aerodrome_window_ils_gp_template: str = " (ILS GP {altitude}ft)"
    aerodrome_window_missing_runways_text: str = "No runways configured"
    aerodrome_window_heading_color: tuple[int, int, int] = (255, 255, 255)
    aerodrome_window_runway_color: tuple[int, int, int] = (220, 220, 220)
    aerodrome_window_button_gap: int = 8

    # Command-entry window layout, editing, and keypad behavior.
    command_window_callsign_x: int = 12
    command_window_callsign_y: int = 38
    command_window_preview_x: int = 12
    command_window_preview_y: int = 72
    command_input_x: int = 12
    command_input_y: int = 112
    command_input_right_margin: int = 24
    command_input_height: int = 34
    command_input_text_inset_x: int = 6
    command_input_text_inset_y: int = 8
    command_input_border_width: int = 1
    command_input_cursor_inset_y: int = 5
    command_input_cursor_right_margin: int = 5
    command_visible_text_inset: int = 12
    command_error_message_gap: int = 8
    command_conditional_symbol: str = "@"
    command_keypad_arrow_keys: dict[str, str] = {
        "8": "↑",
        "2": "↓",
        "4": "←",
        "6": "→",
    }
    command_no_selection_text: str = "No aircraft selected"
    command_select_aircraft_error: str = "Select an aircraft first"
    command_no_active_runway_error: str = "No active runway available for approach"
    command_window_title: str = "Commands"
    command_preview_prefix: str = "Command: "
    conditional_keypad_digit: str = "5"
    command_input_cursor_width: int = 1

    # Bright squawk keypad and list.
    bright_keypad_top: int = 72
    bright_keypad_left: int = 14
    bright_key_width: int = 54
    bright_key_height: int = 29
    bright_key_step_x: int = 64
    bright_key_step_y: int = 34
    bright_list_top: int = 248
    bright_list_x: int = 12
    bright_list_width_margin: int = 24
    bright_list_bottom_margin: int = 302
    bright_list_row_height: int = 22
    bright_select_button_height: int = 30
    bright_select_button_bottom: int = 42
    bright_select_button_horizontal_margin: int = 14
    bright_placement_margin: int = 10
    bright_placement_top: int = 60
    bright_empty_squawk: str = "----"
    bright_remove_hint: str = "Click a squawk to remove"
    bright_input_top: int = 34
    bright_hint_top: int = 218
    bright_row_text_x: int = 6
    bright_row_text_y: int = 2
    bright_delete_x: int = 20
    bright_list_background: tuple[int, int, int] = (55, 55, 55)

    # Conditional-clearance list.
    conditional_row_height: int = 22
    conditional_delete_button_size: int = 18
    conditional_content_margin: int = 12
    conditional_content_top: int = 8
    conditional_delete_gap: int = 8
    conditional_delete_button_border_width: int = 1
    conditional_delete_button_background: tuple[int, int, int] = (100, 45, 45)
    conditional_delete_button_border: tuple[int, int, int] = (210, 100, 100)
    conditional_delete_button_text: tuple[int, int, int] = (255, 220, 220)
    conditional_content_vertical_margin: int = 12
    conditional_window_title: str = "Conditional clearances"
    conditional_fired_label: str = "FIRED"
    conditional_pending_label: str = "PENDING"

    # Compact aircraft information window.
    info_content_left: int = 12
    info_first_line_y: int = 8
    info_second_line_y: int = 32
    info_empty_text_y: int = 12
    info_content_right_margin: int = 24
    info_window_title: str = "Aircraft info"

    # Meteo display layout.
    meteo_content_top: int = 18
    meteo_row_step: int = 38
    meteo_label_x: int = 14
    meteo_value_x: int = 170
    meteo_window_title: str = "Meteo"

    # QDM annotations and geometry.
    qdm_hit_tolerance_px: int = 8
    qdm_point_snap_tolerance_px: int = 15
    qdm_line_width: int = 2
    qdm_label_background_padding_x: int = 6
    qdm_label_background_padding_y: int = 2

    # Airspace display: line widths are pixels; radii in input data are NM.
    airspace_line_width: int = 2
    airspace_min_circle_radius_px: int = 1
    airspace_label_min_width_px: int = 28
    airspace_label_horizontal_padding_px: int = 8
    airspace_label_border_margin_px: int = 5
    airspace_label_vertical_offset_px: int = 8
    runway_line_width: int = 3
    runway_label_vertical_offset_px: int = 10
    color_runway_map: tuple[int, int, int] = (85, 85, 85)
    color_localizer: tuple[int, int, int] = (100, 190, 255)
    localizer_length_nm: float = 20.0
    localizer_dash_length_nm: float = 1.0
    localizer_gap_length_nm: float = 1.0
    localizer_guide_distances_nm: tuple[float, ...] = (10.0, 15.0, 20.0)
    localizer_guide_half_width_nm: float = 1.0
    localizer_line_width: int = 2
    approach_intercept_lookahead_nm: float = 5.0
    approach_clearance_command: str = "CI"
    airspace_altitude_ground_label: str = "GND"

    # Aircraft route preview and estimated-time display.
    route_line_width: int = 2
    route_eta_offset_x: int = 8
    route_eta_offset_y: int = 8
    route_eta_background_padding_x: int = 4
    route_eta_background_padding_y: int = 2
    route_eta_unavailable: str = "--:--"
    seconds_per_minute: int = 60
    seconds_per_hour: int = 3600
    seconds_per_day: int = 86400
    milliseconds_per_second: int = 1000
    aircraft_waypoint_capture_min_nm: float = 0.5
    aircraft_window_navigation_title_x: int = 200
    aircraft_window_navigation_title_y: int = 11
    aircraft_window_prompt_x: int = 14
    aircraft_window_prompt_y: int = 18
    aircraft_window_fix_value_width_reduction: int = 55

    # Miscellaneous display defaults.
    qnh_placeholder: str = "-- hPa"
    no_aircraft_selected_text: str = "Select an aircraft."
    no_conditional_clearances_text: str = "No conditional clearances."
    point_icon_size: tuple[int, int] = (30, 30)
