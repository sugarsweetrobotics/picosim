#!/usr/bin/env python
# encoding: utf-8
import logging, math
from dataclasses import asdict, dataclass
import pyproj

logger = logging.getLogger('picosim.projection_manager')

@dataclass
class Velocity2D:
    x: float
    y: float
    theta: float

    @classmethod
    def from_tuple(cls, vel: tuple):
        return cls(vel[0], vel[1], vel[2] if len(vel) > 2 else 0.0)

    def to_tuple(self):
        return (self.x, self.y, self.theta)
@dataclass
class Pose2D:
    x: float
    y: float
    theta: float = 0.0

    @classmethod
    def from_tuple(cls, coord: tuple):
        return cls(coord[0], coord[1], coord[2] if len(coord) > 2 else 0.0)

    def to_tuple(self):
        return (self.x, self.y, self.theta)
@dataclass
class GPSPoint:
    latitude: float
    longitude: float
    azimuth: float = 0.0

    @classmethod
    def from_tuple(cls, coord: tuple):
        return cls(longitude=coord[0], latitude=coord[1], azimuth=coord[2] if len(coord) > 2 else 0.0)

    @classmethod
    def from_dict(cls, coord: dict):
        return cls(coord.get('latitude', 0.0), coord.get('longitude', 0.0), coord.get('azimuth', 0.0))

    def to_tuple(self):
        return (self.longitude, self.latitude, self.azimuth)

    def to_dict(self):
        return asdict(self)

@dataclass
class ProjectionSetting:
    cartesian_coordinate_system: str
    ellipsoidal_coordinate_system: str
    base_point_gps: GPSPoint

def load_projection_setting(setting: dict) -> ProjectionSetting:
    return ProjectionSetting(cartesian_coordinate_system=setting.get('cartesian_coordinate_system', "epsg:6674"),
                             ellipsoidal_coordinate_system=setting.get('ellipsoidal_coordinate_system', "epsg:4326"),
                             base_point_gps=GPSPoint.from_tuple(setting.get('base_point_gps', (135.0013, 34.6497, 0.0))))


class ProjectionManager(object):
    def __init__(self, projection_setting: ProjectionSetting ):
        logger.debug(f'ProjectionManager({projection_setting}) called')
        self._coordinate_system = projection_setting.cartesian_coordinate_system
        self._gps_coordinate_system = projection_setting.ellipsoidal_coordinate_system
        self._base_point_gps = projection_setting.base_point_gps
        self._setting = projection_setting
        # always_xy=True,  order is lon, lat
        self._gps_to_xyz = pyproj.Transformer.from_crs(self._gps_coordinate_system, self._coordinate_system, always_xy=True)
        self._xyz_to_gps = pyproj.Transformer.from_crs(self._coordinate_system, self._gps_coordinate_system, always_xy=True)
        self._base_point_xyz = Pose2D.from_tuple((0, 0, 0))
        self._base_point_xyz = self.gps_to_xyz(self._setting.base_point_gps)

    @property
    def coordinate_system(self):
        return self._coordinate_system

    @property
    def base_point_gps(self):
        return self._base_point_gps

    def gps_to_xyz(self, point: GPSPoint) -> Pose2D:
        logger.debug(f'gps_to_xyz({point})')
        xyz_point: tuple = self._gps_to_xyz.transform(*point.to_tuple())
        # logger.info(f'gps_to_xyz({point})')
        return Pose2D.from_tuple((xyz_point[0]-self._base_point_xyz.x, xyz_point[1]-self._base_point_xyz.y, point.azimuth-self._base_point_xyz.theta))

    def xyz_to_gps(self, point: Pose2D) -> GPSPoint:
        logger.debug(f'xyz_to_gps({point}) called')
        gps_point : tuple = self._xyz_to_gps.transform(point.x+self._base_point_xyz.x, point.y+self._base_point_xyz.y)
        # logger.info(f'gps_point is {gps_point}')
        return GPSPoint.from_tuple((gps_point[0], gps_point[1], theta_to_azimuth(point.theta)))

def theta_to_azimuth(theta_in_xyz):
    return -theta_in_xyz / math.pi * 180.0