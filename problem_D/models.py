from typing import Optional


class Coordinate:
    def __init__(self, lat, lon, altitude_m=0.0):
        self.lat = lat
        self.lon = lon
        self.altitude_m = altitude_m


class UserData:
    """Mutable user container."""
    def __init__(self, name, email, active=True):
        self.name = name
        self.email = email
        self.active = active

    def get_info(self):
        return {"name": self.name, "email": self.email, "active": self.active}


def create_user(name: str, email: str, role: str = "member") -> dict:
    return {"name": name, "email": email, "role": role}


def get_status(user) -> Optional[str]:
    if user.get("active"):
        return "active"
    return None
