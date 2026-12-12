from pages.Variables import Variables


class Camera:

    def __init__(self):
        self.cam_offset_x = 0
        self.cam_offset_y = 0
        self.zoom = Variables.camera_initial_zoom

    def set_center(self, screen_width, screen_height):
        self.cam_offset_x = -screen_width / 2
        self.cam_offset_y = -screen_height / 2
