



from dataclasses import dataclass
from typing import List

from picosim.projection_manager import GPSPoint


@dataclass
class Waypoint:
    point: GPSPoint

    @classmethod
    def from_dict(cls, v):
        print('WP:', v)
        return Waypoint(point=GPSPoint.from_dict(v['point']))

@dataclass
class Path:
    waypoints: List[Waypoint]

    @classmethod
    def from_dict(cls, v):
        return Path(waypoints=[Waypoint.from_dict(e) for e in v['waypoints']])

