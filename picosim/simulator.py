#!/usr/bin/env python
"""
ロボットシミュレータ本体
@date 2022/11/27
@author Yuki Suga (SSR)
@email ysuga@ysuga.net
"""


from dataclasses import dataclass
import threading, time, logging
from typing import List
from .robot import PicoRobot
from .projection_manager import ProjectionManager


class RangeOutOfBoundError(Exception): pass

logger = logging.getLogger('picosim.simulator')


@dataclass
class SimulatorSetting:
    version: str
    type: str
    gps_base_point: tuple
    update_rate: float

def load_simulator_setting(setting: dict) -> SimulatorSetting:
    gps_base_point = setting.get('gps_base_point', (0.0, 0.0))
    return SimulatorSetting(version=setting.get('version', '1.0'),
                            type=setting.get('type', 'pico_simulator'),
                            gps_base_point=gps_base_point,
                            update_rate=setting.get('update_rate', 10.0))

class PicoSimulator(object):
    """ シミュレータクラス """

    def __init__(self, simulator_setting: SimulatorSetting, projection_manager):
        logger.debug(f'PicoSimulator.init(base={simulator_setting.gps_base_point}, projection_mgr={projection_manager}) called')
        self._projection_manager = projection_manager
        self._setting = simulator_setting
        self._robots: List[PicoRobot] = []
        self._is_shutdown = True

    def register_robot(self, robot: PicoRobot):
        self._robots.append(robot)

    def reset(self):
        for r in self._robots:
            r.reset()

    def robot_num(self):
        return len(self._robots)

    def robot(self, index):
        if index >= len(self._robots) or index < 0:
            raise RangeOutOfBoundError()
        return self._robots[index]

    def start(self):
        """ バックグラウンドでの自動アップデートを開始 """
        logger.info('PicoSimulator.start() called')
        self._startTime = time.time()
        self._is_shutdown = False
        self._thread = threading.Thread(target=self._routine)
        self._thread.daemon = True
        self._thread.start()

    def shutdown(self):
        """ バックグラウンドでの自動アップデートを停止 """
        logger.info('PicoSimulator.shutdown() called')
        if self._is_shutdown:
            logger.warning('PicoSimulator.shutdown(): already shutdown')
            return
        self._is_shutdown = True
        self._thread.join()

    def _routine(self):
        logger.debug('PicoSimulator._routine() started')
        update_sleep_time = 1.0 / self._setting.update_rate
        while not self._is_shutdown:
            self._update()
            time.sleep(update_sleep_time)
        logger.debug('PicoSimulator._routine() terminated')
        return

    def _update(self):
        current_time = time.time()
        for r in self._robots:
            r.update(current_time)