from typing import TYPE_CHECKING

import pygame

from pages.Variables import Variables
from pages.radar.helpers.conversion_helper import world_to_screen_x, world_to_screen_y

if TYPE_CHECKING:
    from pages.radar.Main import Main


class EventHandler:

    def __init__(self, parent: "Main"):
        self.parent = parent

        # Object currently being interacted with
        self.dragging_label = None
        self.dragging_aircraft = None
        self.dragging_window = None

    def handle_event(self, event: pygame.event.Event):

        if (
            event.type == pygame.KEYDOWN
            and event.key == getattr(pygame, f"K_{Variables.fullscreen_key}")
        ):
            self.parent.toggle_windowed_fullscreen()
            return

        if event.type in (pygame.KEYDOWN, pygame.TEXTINPUT, pygame.MOUSEWHEEL):
            for window in reversed(self.parent.screen.windows):
                if window.handle_event(event):
                    return

        # Quit
        if (
            event.type == pygame.QUIT
            or (
                event.type == pygame.KEYDOWN
                and event.key == getattr(pygame, f"K_{Variables.quit_key}")
            )
        ):
            self.parent.is_running = False

        # Mouse wheel
        elif event.type == pygame.MOUSEWHEEL:
            self.handle_event_scroll(event)

        # Mouse button down
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self.handle_event_mouseclick(event)

        # Mouse button up
        elif event.type == pygame.MOUSEBUTTONUP:
            self.handle_event_mouseclick_off(event)

        # Mouse movement
        elif event.type == pygame.MOUSEMOTION:
            self.handle_mouse_motion(event)
        elif event.type == pygame.VIDEORESIZE:
            if not self.parent.is_windowed_fullscreen:
                self.parent.windowed_size = event.size
                self.parent.resize_window(*event.size, flags=pygame.RESIZABLE)

    # ------------------------------------------------------------------
    # Mouse wheel
    # ------------------------------------------------------------------

    def handle_event_scroll(self, event: pygame.event.Event):

        mouse_x, mouse_y = pygame.mouse.get_pos()

        # Convert mouse position to world coordinates
        world_x = (
            mouse_x + self.parent.camera.cam_offset_x
        ) / self.parent.camera.zoom

        world_y = (
            -(mouse_y + self.parent.camera.cam_offset_y)
        ) / self.parent.camera.zoom

        zoom_factor = (
            Variables.camera_zoom_in_factor
            if event.y > 0
            else Variables.camera_zoom_out_factor
        )

        self.parent.camera.zoom *= zoom_factor

        self.parent.camera.zoom = max(
            Variables.camera_min_zoom,
            min(self.parent.camera.zoom, Variables.camera_max_zoom)
        )

        # Keep the point under the mouse stationary
        self.parent.camera.cam_offset_x = (
            world_x * self.parent.camera.zoom - mouse_x
        )

        self.parent.camera.cam_offset_y = (
            -world_y * self.parent.camera.zoom - mouse_y
        )

    # ------------------------------------------------------------------
    # Mouse button down
    # ------------------------------------------------------------------

    def handle_event_mouseclick(self, event: pygame.event.Event):

        mouse_pos = event.pos

        if event.button == 1:
            self.parent.left_click_on = True
            if self.parent.bright_window.select_armed:
                click_on_window = self.parent.screen.main_menu.rect.collidepoint(mouse_pos) or any(
                    window.visible and window.rect.collidepoint(mouse_pos)
                    for window in self.parent.screen.windows
                )
                if not click_on_window:
                    for aircraft in reversed(self.parent.aircraft_handler.aircraft_list):
                        aircraft_x = world_to_screen_x(
                            aircraft.pos_x,
                            self.parent.camera.cam_offset_x,
                            self.parent.camera.zoom,
                        )
                        aircraft_y = world_to_screen_y(
                            aircraft.pos_y,
                            self.parent.camera.cam_offset_y,
                            self.parent.camera.zoom,
                        )
                        aircraft_rect = pygame.Rect(
                            0, 0, aircraft.body_width, aircraft.body_height
                        )
                        aircraft_rect.center = (aircraft_x, aircraft_y)
                        if aircraft.label.contains_point(mouse_pos) or aircraft_rect.collidepoint(mouse_pos):
                            self.parent.bright_window.toggle_aircraft_brightness(aircraft)
                            return

            # ----------------------------------------------------------
            # 1. WINDOWS HAVE PRIORITY
            # ----------------------------------------------------------

            for window in self.parent.screen.windows:
                if window.visible and window.rect.collidepoint(mouse_pos):
                    if window is self.parent.aircraft_window:
                        self.parent.command_window.blur_input()
                    elif window is self.parent.command_window:
                        self.parent.aircraft_window.finish_edit()
                    elif self.parent.command_window.editing:
                        self.parent.command_window.blur_input()
                    elif self.parent.aircraft_window.editing_field is not None:
                        self.parent.aircraft_window.finish_edit()
                if window.mouse_down(mouse_pos):
                    self.dragging_window = window
                    return

            if self.parent.screen.main_menu.rect.collidepoint(mouse_pos):
                self.parent.screen.main_menu.mouse_down(mouse_pos)
                return

            if self.parent.qdm_tool.active:
                self.parent.qdm_tool.add_point(
                    self.get_qdm_endpoint(mouse_pos)
                )
                self.parent.main_menu.window_buttons["QDM"].selected = self.parent.qdm_tool.active
                return

            # ----------------------------------------------------------
            # 2. AIRCRAFT LABELS
            # ----------------------------------------------------------

            for aircraft in self.parent.aircraft_handler.aircraft_list:

                if aircraft.label.mouse_down(
                        mouse_pos,
                        self.parent.camera,
                        aircraft
                ):
                    self.parent.aircraft_window.select_aircraft(aircraft)
                    self.parent.command_window.prepare_for_aircraft_selection()
                    self.dragging_label = aircraft.label
                    self.dragging_aircraft = aircraft
                    return

            # ----------------------------------------------------------
            # 3. AIRCRAFT
            # ----------------------------------------------------------

            if not self.parent.screen.main_menu.rect.collidepoint(mouse_pos):
                for aircraft in reversed(self.parent.aircraft_handler.aircraft_list):
                    aircraft_x = world_to_screen_x(
                        aircraft.pos_x,
                        self.parent.camera.cam_offset_x,
                        self.parent.camera.zoom,
                    )
                    aircraft_y = world_to_screen_y(
                        aircraft.pos_y,
                        self.parent.camera.cam_offset_y,
                        self.parent.camera.zoom,
                    )
                    aircraft_rect = pygame.Rect(
                        0,
                        0,
                        aircraft.body_width,
                        aircraft.body_height,
                    )
                    aircraft_rect.center = (aircraft_x, aircraft_y)

                    if aircraft_rect.collidepoint(mouse_pos):
                        self.parent.aircraft_window.select_aircraft(aircraft)
                        self.parent.command_window.prepare_for_aircraft_selection()
                        return

                self.parent.aircraft_window.clear_selection()

            # ----------------------------------------------------------
            # 3. MAIN MENU
            # ----------------------------------------------------------

            self.parent.screen.main_menu.mouse_down(mouse_pos)

        elif event.button == 2:
            if self.parent.screen.main_menu.rect.collidepoint(mouse_pos) or any(
                window.visible and window.rect.collidepoint(mouse_pos)
                for window in self.parent.screen.windows
            ):
                return
            for aircraft in reversed(self.parent.aircraft_handler.aircraft_list):
                if aircraft.label.contains_point(mouse_pos):
                    aircraft.show_route = not aircraft.show_route
                    return
            self.parent.middle_click_on = True

        elif event.button == 3:
            if self.parent.qdm_tool.active:
                self.parent.qdm_tool.set_active(False)
                self.parent.main_menu.window_buttons["QDM"].selected = False
                return
            if self.parent.qdm_tool.delete_at(mouse_pos, self.parent.camera):
                return
            self.parent.right_click_on = True

    # ------------------------------------------------------------------
    # Mouse button up
    # ------------------------------------------------------------------

    def handle_event_mouseclick_off(self, event: pygame.event.Event):

        mouse_pos = event.pos

        if event.button == 1:

            self.parent.left_click_on = False

            # Window dragging takes priority
            if self.dragging_window is not None:
                self.dragging_window.mouse_up(mouse_pos)
                self.dragging_window = None
                return

            # Label dragging
            if self.dragging_label is not None:
                self.dragging_label.mouse_up()
                self.dragging_label = None
                self.dragging_aircraft = None
                return

            self.parent.screen.main_menu.mouse_up(mouse_pos)

        elif event.button == 2:
            self.parent.middle_click_on = False

        elif event.button == 3:
            self.parent.right_click_on = False


    # ------------------------------------------------------------------
    # Mouse movement
    # ------------------------------------------------------------------

    def handle_mouse_motion(self, event):

        mouse_pos = event.pos

        # ----------------------------------------------------------
        # WINDOW DRAGGING
        # ----------------------------------------------------------

        if self.dragging_window is not None:
            self.dragging_window.mouse_drag(mouse_pos)
            return

        # ----------------------------------------------------------
        # LABEL HOVER
        # ----------------------------------------------------------

        hovered_aircraft = None
        for aircraft in self.parent.aircraft_handler.aircraft_list:
            aircraft.label.update_hover(mouse_pos)
            if aircraft.label.contains_point(mouse_pos):
                hovered_aircraft = aircraft
        cursor_over_overlay = (
            self.parent.screen.main_menu.rect.collidepoint(mouse_pos)
            or any(
                window.visible and window.rect.collidepoint(mouse_pos)
                for window in self.parent.screen.windows
            )
        )
        if hovered_aircraft is not None and not cursor_over_overlay:
            self.parent.info_window.set_aircraft(hovered_aircraft)

        # ----------------------------------------------------------
        # LABEL DRAGGING
        # ----------------------------------------------------------

        if (
                self.dragging_label is not None
                and self.dragging_aircraft is not None
        ):
            self.dragging_label.mouse_drag(
                mouse_pos,
                self.parent.camera,
                self.dragging_aircraft
            )
            return

        # ----------------------------------------------------------
        # MENU HOVER
        # ----------------------------------------------------------

        self.parent.screen.main_menu.update_mouse(mouse_pos)

        # ----------------------------------------------------------
        # CAMERA PAN
        # ----------------------------------------------------------

        if (
                self.parent.middle_click_on
                or self.parent.right_click_on
        ):
            self.handle_event_mouse_middle_click_drag(event)


    def handle_event_mouse_middle_click_drag(
            self,
            event: pygame.event.Event
    ):

        if isinstance(event.rel, tuple) and len(event.rel) == 2:

            self.parent.camera.cam_offset_x -= event.rel[0]
            self.parent.camera.cam_offset_y -= event.rel[1]

    def get_qdm_endpoint(self, mouse_pos):
        for aircraft in reversed(self.parent.aircraft_handler.aircraft_list):
            aircraft_x = world_to_screen_x(
                aircraft.pos_x,
                self.parent.camera.cam_offset_x,
                self.parent.camera.zoom,
            )
            aircraft_y = world_to_screen_y(
                aircraft.pos_y,
                self.parent.camera.cam_offset_y,
                self.parent.camera.zoom,
            )
            aircraft_rect = pygame.Rect(
                0, 0, aircraft.body_width, aircraft.body_height
            )
            aircraft_rect.center = (aircraft_x, aircraft_y)
            if aircraft_rect.collidepoint(mouse_pos) or aircraft.label.contains_point(mouse_pos):
                return aircraft

        nearest_point = None
        nearest_distance = Variables.qdm_point_snap_tolerance_px
        for point in self.parent.airspace.points:
            point_x = world_to_screen_x(
                point.pos_x,
                self.parent.camera.cam_offset_x,
                self.parent.camera.zoom,
            )
            point_y = world_to_screen_y(
                point.pos_y,
                self.parent.camera.cam_offset_y,
                self.parent.camera.zoom,
            )
            distance = pygame.math.Vector2(mouse_pos).distance_to((point_x, point_y))
            if distance <= nearest_distance:
                nearest_point = point
                nearest_distance = distance
        if nearest_point is not None:
            return nearest_point

        return (
            (mouse_pos[0] + self.parent.camera.cam_offset_x)
            / self.parent.camera.zoom,
            -(mouse_pos[1] + self.parent.camera.cam_offset_y)
            / self.parent.camera.zoom,
        )

    def handle_label_field_click(
            self,
            aircraft,
            field_name: str
    ):
        if field_name == "act_level":
            print("# Open altitude window of acft {}".format(aircraft.squawk))
            pass

        elif field_name == "req_level":
            print("# Open requested altitude window of acft {}".format(aircraft.squawk))
            pass

        elif field_name == "ssr":
            print("# Open squawk window of acft {}".format(aircraft.squawk))
            pass

        elif field_name == "callsign":
            print("# Open callsign/aircraft information window of acft {}".format(aircraft.squawk))
            pass