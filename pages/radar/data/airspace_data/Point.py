import os

import pygame
from pygame import Surface

from pages.Variables import Variables


class Point:
    pygame_img: Surface = None
    icon_size = Variables.point_icon_size
    default_icon: str = Variables.radar_default_point_icon

    def __init__(
            self,
            name: str,
            abbreviation: str,
            type_of_point: str,
            lat: int | float,
            long: int | float,
            pos_x: int | float = 0,
            pos_y: int | float = 0,
    ):
        self.name = name
        self.abbreviation = abbreviation
        self.type_of_point = type_of_point
        self.lat = lat
        self.long = long
        self.pos_x = pos_x
        self.pos_y = pos_y

    def set_image_file(self, root_dir: str, icon_file_folder: str, color: str, icon_file_format: str):
        try:
            point_img_file = os.path.join(
                root_dir,
                icon_file_folder,
                "{}_{}{}".format(self.type_of_point, color, icon_file_format)
            )
            img = pygame.image.load(point_img_file).convert_alpha()
            img = pygame.transform.smoothscale(img, self.icon_size)
            self.pygame_img = img
        except FileNotFoundError:
            point_img_file = os.path.join(
                root_dir,
                icon_file_folder,
                "{}_{}{}".format(self.default_icon, color, icon_file_format)
            )
            img = pygame.image.load(point_img_file).convert_alpha()
            img = pygame.transform.smoothscale(img, self.icon_size)
            self.pygame_img = img
