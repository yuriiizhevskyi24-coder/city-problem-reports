import math


class MapsServiceUnavailable(Exception):
    pass


class MapsService:
    def __init__(self, available=True):
        self.available = available

    def validate_location(self, address, latitude, longitude):
        if not self.available:
            raise MapsServiceUnavailable(
                "Maps Service is unavailable"
            )

        if not isinstance(address, str) or not address.strip():
            return False

        if type(latitude) not in (int, float):
            return False

        if type(longitude) not in (int, float):
            return False

        if not (-90 <= latitude <= 90):
            return False

        if not (-180 <= longitude <= 180):
            return False

        return (
            math.isfinite(latitude)
            and math.isfinite(longitude)
        )