from dataclasses import asdict, dataclass
import sys, os, math, time, logging, threading
from .projection_manager import Pose2D, ProjectionManager, GPSPoint, Velocity2D
# from .velocity_controller import VelocityController
# from .velocity_calculator import VelocityCalculator


logger = logging.getLogger('picosim.robot_base')

# Not in use but may be useful in the future
# @dataclass
# class VelocityGain:
#     kp: tuple
#     ki: tuple
#     kd: tuple

# def load_velocity_gain(setting: dict) -> VelocityGain:
#     kp = setting.get('kp', (1.5, 1.5, 0.8))
#     kd = setting.get('kd', (0.0, 0.0, 0.0))
#     ki = setting.get('ki', (0.0, 0.0, 0.0))
#     return VelocityGain(kp=kp, kd=kd, ki=ki)

@dataclass
class ControllerSetting:
    version: str
    type: str
    gps_offset: GPSPoint
    name: str
    max_velocity: Velocity2D
    min_velocity: Velocity2D
    initial_pose: Pose2D

def parse_pose(pose_obj, projection_manager: ProjectionManager):
    if isinstance(pose_obj, (list, tuple)):
        # pose_objがlistかtupleなら
        return Pose2D.from_tuple(pose_obj)
    elif isinstance(pose_obj, (dict)):
        if 'x' in pose_obj.keys():
            return Pose2D.from_tuple((pose_obj['x'], pose_obj['y'], pose_obj['theta']))
        elif 'longitude' in pose_obj.keys():
            gps = GPSPoint(longitude=pose_obj['longitude'], latitude=pose_obj['latitude'], azimuth=pose_obj['azumuth'])
            return projection_manager.gps_to_xyz(gps)
        else:
            raise ValueError()
    else:
        raise ValueError()
    pass

def load_controller_setting(setting: dict, projection_manager: ProjectionManager):
    return ControllerSetting(version=setting.get('version', '1.0'),
                             name=setting.get('name', 'pico_robot0'),
                             type=setting.get('type', 'dummy'),
                             max_velocity=Velocity2D.from_tuple(setting.get('max_velocity', (-1, -1, -1))),
                             min_velocity=Velocity2D.from_tuple(setting.get('min_velocity', (-1, -1, -1))),
                             gps_offset=GPSPoint.from_dict(setting.get('gps_offset', {'longitude': 0.0, 'latitude': 0.0, 'azimuth': 0.0})),
                             initial_pose=Pose2D.from_tuple(setting.get('initial_pose', (0.0, 0.0, 0.0))),
                             )


class PositionCalculator:
    @staticmethod
    def accumulate_velocity(pose: Pose2D, velocity: Velocity2D, dt: float) -> Pose2D:
        if dt <= 0.0:
            return pose
        dx = velocity.x * dt
        dy = velocity.y * dt
        dth = velocity.theta * dt
        sin_th = math.sin(pose.theta)
        cos_th = math.cos(pose.theta)
        new_x = pose.x + (dx * cos_th - dy * sin_th)
        new_y = pose.y + (dx * sin_th + dy * cos_th)
        new_th = pose.theta + dth
        new_th = normalize_angle(new_th)
        return Pose2D(new_x, new_y, new_th)


class RobotBase(object):
    def __init__(self, setting: ControllerSetting, projection_manager:ProjectionManager):
        logger.info(f'RobotBase.init(setting={setting}, projection_mgr={projection_manager}) called')
        self._projection_manager = projection_manager
        self._setting = setting
        logger.debug(f'base_point_gps={self._projection_manager.base_point_gps}')
        self._base_point_xyz = self._projection_manager.gps_to_xyz(self._projection_manager.base_point_gps)
        self._current_pose = setting.initial_pose
        self._battery_voltage = -1
        self._current_velocity = Velocity2D.from_tuple((0, 0, 0))
        self._target_velocity = Velocity2D.from_tuple((0, 0, 0))
        self._update_start_time = time.time()
        self._gps = None
        logger.debug(f'base_point_xyz={self._base_point_xyz}')
        pass

    def __str__(self):
        return "RobotBase(pose=%s)" % (str(self._current_pose))

    def update(self, current_time):
        logger.debug(f'RobotBase.update(current_time={current_time}) called')
        dt = current_time - self._update_start_time
        self._update_velocity()
        self._current_pose = PositionCalculator.accumulate_velocity(self._current_pose, self._current_velocity, dt)
        self._gps = None
        self._update_start_time = current_time
        logger.debug(f'RobotBase.update(dt={dt}) -> pose={self._current_pose}, velocity={self._current_velocity}')

    def _update_velocity(self):
        self._current_velocity = self._target_velocity

    def name(self) -> str:
        return self._setting.name

    def battery(self) -> float:
        return self._battery_voltage

    def current_velocity(self) -> Velocity2D:
        return self._current_velocity

    def current_pose(self) -> Pose2D:
        return self._current_pose

    def target_velocity(self) -> Velocity2D:
        return self._target_velocity

    def set_target_velocity(self, target_velocity: Velocity2D) -> object:
        logger.debug('RobotBase.set_velocity(x=%f, y=%f, theta=%f)' % (target_velocity.x, target_velocity.y, target_velocity.theta))
        self._target_velocity = Velocity2D(x=cap(target_velocity.x, self.min_velocity().x, self.max_velocity().x),
                                           y=cap(target_velocity.y, self.min_velocity().y, self.max_velocity().y),
                                           theta=cap(target_velocity.theta, self.min_velocity().theta, self.max_velocity().theta))
        return self

    def max_velocity(self) -> Velocity2D:
        return self._setting.max_velocity

    def min_velocity(self) -> Velocity2D:
        return self._setting.min_velocity

    def get_coordinate_system(self):
        return self._projection_manager.coordinate_system

    def base_point_gps(self) -> GPSPoint:
        return self._projection_manager.base_point_gps

    def base_point(self) -> Pose2D:
        """Get the base point in the local coordinate system.

        Returns:
            tuple: The base point (x, y) in the local coordinate system.
        """
        return self._base_point_xyz

    def set_base_point(self, base_point_gps: GPSPoint):
        self._base_point_gps = base_point_gps
        self._base_point_xyz = self._projection_manager.gps_to_xyz(base_point_gps)

    def get_gps(self):
        if self._gps is None:
            self._gps = self._projection_manager.xyz_to_gps(self._current_pose)
        return self._gps

    def reset(self):
        self._current_velocity = Velocity2D(0, 0, 0) # vx, vy, wz
        self._pose = self._setting.initial_pose # x, y, theta
        self._gps = None

    def get_info(self):
        info = {
            'name': self.name(),
            'type': self._setting.type,
            'coordinate_system': self.get_coordinate_system(),
            'base_point_gps': asdict(self.base_point_gps()),
            'base_point': asdict(self.base_point()),
            'max_velocity': asdict(self.max_velocity()),
            'min_velocity': asdict(self.min_velocity()),
            'current_pose': asdict(self.current_pose()),
            'current_pose_gps': asdict(self.get_gps()),
            'current_velocity': asdict(self.current_velocity()),
            'target_velocity': asdict(self.target_velocity()),
            'battery_voltage': self.battery(),
        }
        logger.debug(f'RobotBase.get_info() returns="{info}"')
        return info


def degrees(angle):
    return angle / math.pi * 180.0

def radians(angle):
    return angle / 180.0 * math.pi

def normalize_angle(angle):
    while angle > math.pi:
        angle = angle - 2*math.pi
    while angle <= -math.pi:
        angle = angle + 2*math.pi
    return angle

def cap(v, Vmin, Vmax, Vdead = 0):
    if math.fabs(v) < Vdead:
        return 0.0
    if Vmin > 0.0 and math.fabs(v) < Vmin:
        return Vmin if v > 0.0 else -Vmin
    if Vmax > 0.0 and math.fabs(v) > Vmax:
        return Vmax if v > 0.0 else -Vmax
    return v