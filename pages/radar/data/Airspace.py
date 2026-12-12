import json

from pages.Variables import Variables
from pages.radar.data.airspace_data.Area import Area
from pages.radar.data.airspace_data.Point import Point
from pages.radar.helpers.conversion_helper import convert_lat_and_long_to_radar, lat_long_to_local


class Airspace:

    def __init__(self):
        self.name = ""
        self.center = ""

        self.default_zoom = Variables.default_airspace_zoom

        # Geographic origin of the simulation
        self.origin_lat = 0.0
        self.origin_lon = 0.0

        self.points = []
        self.areas = []
        self.aerodromes = []
        self.aerodrome = self.aerodromes

    def load(self, airspace_file_path: str):

        with open(airspace_file_path, "r") as raw_data:
            data = json.load(raw_data)

        self.name = data["name"]
        self.center = data["center"]
        self.default_zoom = data.get(
            "default_zoom",
            Variables.default_airspace_zoom,
        )

        # --------------------------------------------------
        # FIND ORIGIN
        # --------------------------------------------------

        origin_lon = None
        origin_lat = None

        for point_name, pt in data["points"].items():

            lon, lat = convert_lat_and_long_to_radar(
                pt["coord"]
            )

            if (
                str(point_name).upper()
                == str(self.center).upper()
                or
                str(pt.get("ABBR")).upper()
                == str(self.center).upper()
            ):
                origin_lon = lon
                origin_lat = lat
                break

        if origin_lon is None or origin_lat is None:
            raise ValueError(
                f"Could not find airspace center '{self.center}'"
            )

        self.origin_lon = origin_lon
        self.origin_lat = origin_lat

        # --------------------------------------------------
        # POINTS
        # --------------------------------------------------

        self.points = []

        for point_name, pt in data["points"].items():

            lon, lat = convert_lat_and_long_to_radar(
                pt["coord"]
            )

            x, y = lat_long_to_local(
                lat,
                lon,
                self.origin_lat,
                self.origin_lon
            )

            new_point = Point(
                point_name,
                pt.get("ABBR"),
                pt.get("TYPE"),
                lat,
                lon,
                x,
                y
            )

            self.points.append(new_point)

        # --------------------------------------------------
        # AREAS
        # --------------------------------------------------

        self.areas = [
            self.load_area(name, area, "area")
            for name, area in data.get("areas", {}).items()
        ]
        restricted_areas = data.get(
            "restricted_areas",
            data.get("restricted_ares", []),
        )
        self.areas.extend(
            self.load_area(
                area.get("name", f"Restricted {index + 1}"),
                area,
                "restricted",
            )
            for index, area in enumerate(restricted_areas)
        )

        self.aerodromes = []
        for aerodrome_data in data.get("aerodromes", []):
            ctr_data = {
                **aerodrome_data,
                "coord": aerodrome_data.get("ctr", aerodrome_data.get("coord", [])),
            }
            ctr = self.load_area(
                aerodrome_data.get("name", aerodrome_data.get("ICAO", "CTR")),
                ctr_data,
                "ctr",
            )
            runways = []
            for runway in aerodrome_data.get("rwy", []):
                active_end = int(runway.get("active_end", 1))
                if active_end not in (1, 2):
                    raise ValueError(
                        f"Runway active_end must be 1 or 2: {runway.get('id', 'unknown')}"
                    )
                threshold_1 = self.convert_coordinate(runway["threshold_1"])
                threshold_2 = self.convert_coordinate(runway["threshold_2"])
                runways.append({
                    **runway,
                    "active_end": active_end,
                    "threshold_1_converted": threshold_1,
                    "threshold_2_converted": threshold_2,
                })
            self.aerodromes.append({
                "name": aerodrome_data.get("name", ""),
                "icao": aerodrome_data.get("ICAO", ""),
                "ctr": ctr,
                "runways": runways,
            })
        self.aerodrome = self.aerodromes

    def convert_coordinate(self, coordinate: str) -> tuple[float, float]:
        lon, lat = convert_lat_and_long_to_radar(coordinate)
        return lat_long_to_local(
            lat,
            lon,
            self.origin_lat,
            self.origin_lon,
        )

    def load_area(self, name: str, data: dict, category: str) -> Area:
        area_type = str(data.get("type", "polygon")).lower()
        if area_type == "circle":
            center_raw = data.get("center")
            if not center_raw:
                raise ValueError(f"Circle area '{name}' is missing its center")
            radius = float(data["radius"])
            if radius <= 0:
                raise ValueError(f"Circle area '{name}' radius must be positive")
            return Area(
                name=name,
                area_type=area_type,
                center_raw=center_raw,
                center_converted=self.convert_coordinate(center_raw),
                radius=radius,
                limit_low=data.get("limit_low"),
                limit_high=data.get("limit_high"),
                highest_alt=data.get("highest_alt"),
                lowest_alt=data.get("lowest_alt"),
                category=category,
            )

        if area_type != "polygon":
            raise ValueError(
                f"Unsupported geometry '{area_type}' for airspace area '{name}'"
            )

        raw_coordinates = data.get("coord", [])
        if len(raw_coordinates) < 3:
            raise ValueError(f"Polygon area '{name}' needs at least three coordinates")
        return Area(
            name=name,
            area_type=area_type,
            coordinates_raw=raw_coordinates,
            coordinates_converted=[
                self.convert_coordinate(coordinate)
                for coordinate in raw_coordinates
            ],
            limit_low=data.get("limit_low"),
            limit_high=data.get("limit_high"),
            highest_alt=data.get("highest_alt"),
            lowest_alt=data.get("lowest_alt"),
            category=category,
        )