#!/usr/bin/env python
import math, time, sys, logging
from typing import Tuple

from fastapi import Path

from picosim.navigator import PicoSimNavigator
from .projection_manager import ProjectionManager
# from .velocity_controller import VelocityController
# from .velocity_calculator import VelocityCalculator
from .robot_base import ControllerSetting, RobotBase

logger = logging.getLogger('picosim.robot')

class PicoRobot(RobotBase):

    def __init__(self, setting: ControllerSetting, projection_manager: ProjectionManager):
        """Initialize the PicoRobot.

        Args:
            base_point_gps (tuple): The GPS coordinates (longitude, latitude) of the base point.
            coordinate_system (str, optional): The coordinate system to use. Defaults to 'epsg:6674'.
            name (str, optional): The name of the robot. Defaults to "umidoko_robot".
            projection_manager (ProjectionManager, optional): The projection manager to use. Defaults to None.
            azimuth_offset (float, optional): The azimuth offset to apply. Defaults to 0.0.
            velocity_control_gain_kp (tuple, optional): The proportional gain for velocity control. Defaults to (2.0, 2.0, 1.5).
        """
        logger.debug(f'PicoRobot(setting={setting}, projection_manager={projection_manager}) called')
        super().__init__(setting=setting, projection_manager=projection_manager)

        self._navigator = PicoSimNavigator()
        pass

    def __repr__(self):
        return "PicoRobot(pose=%s)" % (str(self.pose))


    def set_path(self, path: Path):
        self._navigator.set_path(path)

    def get_path(self):
        return self._navigator.get_path()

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



class SimVelocityCalculator(object):


    def __init__(self):
        self.Ko = 0.6
        self.Kvel_decay = 0.995
        pass

    def calc(self, Vcur, Output, Vmax, dt):
        Vnext = self.Kvel_decay * Vcur + Output * self.Ko * dt
        if Vnext > Vmax:
            Vnext = Vmax
        elif Vnext < -Vmax:
            Vnext = -Vmax
        return Vnext

    def calculate_velocity(self, robot: PicoRobot, dt):
        maxVelocity = robot._sim_max_velocity
        currentVelocity = robot._velocity
        output = robot._motor
        # logger.info(f'VelocityCalculator.calculateVelocity({maxVelocity}, {currentVelocity}, {output})')
        return [ self.calc(Vcur, Output, Vmax, dt) for Vcur, Output, Vmax in zip(currentVelocity, output, maxVelocity)]

    def accumulate_velocity(self, pose, velocity, dt):
        x, y, th = pose
        vx, vy, wz = velocity
        ddx = vx * dt
        ddy = vy * dt
        ddth = wz * dt
        cth = math.cos(th + ddth / 2)
        sth = math.sin(th + ddth / 2)
        dx = ddx * cth - ddy * sth
        dy = ddx * sth + ddy * cth
        dth = ddth
        x = x + dx + Xwind * dt
        y = y + dy + Ywind * dt
        th = normalize_angle(th + dth) + Twind
        return (x, y, th)

def test():
    r = PicoRobot((135.530337, 34.684439))
    r._pose = (12.0, 12.0, 0)
    print(r.get_gps())



if __name__ == '__main__':
    test()


