#!/usr/bin/env python
# encoding: utf-8
# coding: utf-8
from contextlib import asynccontextmanager
from dataclasses import dataclass
import os, sys, logging, codecs, traceback
from fastapi.responses import JSONResponse
import yaml, shutil

import uvicorn
import multipart
from fastapi import FastAPI, Request, File, UploadFile, Form, status, Body # , Any
from fastapi.staticfiles import StaticFiles
# from fastapi.requests import Request
from starlette.responses import FileResponse, RedirectResponse

import subprocess

import router_nav
logger = logging.getLogger('main')


from picosim.projection_manager import GPSPoint, ProjectionManager, load_projection_setting
from picosim.robot import PicoRobot
from picosim.robot_base import RobotBase, load_controller_setting
from picosim.simulator import PicoSimulator, SimulatorSetting, load_simulator_setting
import router_robot

picosim_host = os.environ.get('PICOSIM_HOST', "0.0.0.0")
picosim_port = os.environ.get('PICOSIM_PORT', 8080)
picosim_projection_setting = {
    'cartesian_coordinate_system': os.environ.get('PICOSIM_CARTESIAN_COORDINATE', "epsg:6677"),
    'ellipsoidal_coordinate_system': os.environ.get('PICOSIM_ELLIPSOIDAL_COORDINATE', "epsg:4326"),
    'base_point_gps': yaml.load(os.environ.get('PICOSIM_BASE_POINT_GPS', "[135.0013, 34.6497, 0.0]"), yaml.SafeLoader),
}
picosim_robot_max_num = 255
picosim_robot_settings = []
for i in range(picosim_robot_max_num):
    robot_name = os.environ.get(f'PICOSIM_ROBOT{i}', None)
    if robot_name is not None:
        s = {
            'name': robot_name,
            'initial_pose': yaml.load(os.environ.get(f'PICOSIM_ROBOT{i}_INITIAL_POSE', "[0, 0, 0]"), yaml.SafeLoader)
        }
        picosim_robot_settings.append(s)
simulator: PicoSimulator=None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info('Starting up...')
    setup_objects()
    router_robot.setup_routes(app, simulator)
    router_nav.setup_routes(app, simulator)
    yield
    # Shutdown
    logger.info('Shutting down...')
    simulator.shutdown()

def setup_logger(logger_conf_filepath="logger.logconf"):
    """ ロガーの設定
    """
    with open(logger_conf_filepath, 'r', encoding='utf-8') as yml:
        dic= yaml.safe_load(yml)
        from logging import config
        #定義ファイルを使ったloggingの設定
        try:
            config.dictConfig(dic)
        except ValueError as e:
            logger.error('Failed to open log config file: %s', logger_conf_filepath)
            logger.error(' - Exception: ', e)
            logger.error('Setting up MyLogger')
            pass


app = FastAPI(lifespan=lifespan)

cwd = os.path.join(os.path.dirname(__file__), '.')

app.mount("/static", StaticFiles(directory=os.path.join(cwd, "static")), name="static")


@app.get("/")
async def read_index():
    return FileResponse(os.path.join(cwd, 'static/index.html'))


@app.get("/api/version.json")
def api_get_version():
    return "1.0.0"

@app.get("/api/robot_num")
def api_get_robot_num():
    return JSONResponse(content=simulator.robot_num())


@app.get("/api/origin")
def api_get_origin():
    robotInfo = {
        "gps": {
            "latitude": simulator._projection_manager.base_point_gps.latitude,
            "longitude": simulator._projection_manager.base_point_gps.longitude,
            },
        "azimuth": 0,
        "coordinate_system": simulator._projection_manager.coordinate_system,
    }
    return JSONResponse(content=robotInfo)


filepath=''
setting=''

def load_setting(filepath):
    setting = {}
    #  = yaml.safe_load(open(filepath, 'r', encoding="utf-8"))
    # setup_logger(setting['logger']['config'])
    setup_logger()
    logger.info('Starting ud_http_nav_server')

    #ud_router_robot.setup_robot(setting['robot'])
    #ud_router_nav.setup_nav(setting['nav'])
    # port = setting['web']['port']
    #app.include_router(ud_router_nav.router, prefix='/api/ud_nav')
    #app.include_router(ud_router_robot.router, prefix='/api/ud_robot')
    return setting

setting = {}

def setup_objects():
    # logger.info(f'setup({sys.argv}) called')
    # filepath = sys.argv[1]
    filepath=None
    global simulator, setting
    setting = load_setting(filepath)
    simulator = setup(setting)
    logger.info('Starting web server at port %d' % picosim_port)
    simulator.start()


def setup(setting:dict={}) -> RobotBase:
    """起動時に呼ばれる関数。設定値settingからRobotBaseクラスを継承したロボットのオブジェクトを生成する。

    Args:
        setting (dict): _description_. Defaults to default_setting.
    """
    logger.info('setup({setting}) called')
    # projection_manager = ProjectionManager(load_projection_setting(setting.get('projection', {})))
    projection_manager = ProjectionManager(load_projection_setting(picosim_projection_setting))
    simulator = setup_simulator(setting.get('simulator', {}), projection_manager)
    for setting in picosim_robot_settings:
        robot = setup_robot(setting, projection_manager)
        simulator.register_robot(robot)
    return simulator

def setup_simulator(setting: dict, projection_manager: ProjectionManager)-> PicoSimulator:
    return  PicoSimulator(load_simulator_setting(setting), projection_manager=projection_manager)

def setup_robot(setting: dict, projection_manager: ProjectionManager):
    logger.info(f'setup_robot({setting})')
    return PicoRobot(load_controller_setting(setting, projection_manager), projection_manager=projection_manager)


def main():
    logger.info('main() called()')
    try:
        setup_objects()
        # router_robot.setup_routes(app, simulator)
        uvicorn.run("main:app", host=picosim_host, port=picosim_port, access_log=False, reload=True)
    except Exception as e:
        #  logger.error('setting.yaml (%s) is invalid... Exception (str(%s))' % (sys.argv[1], str(e)))
        traceback.print_exc()
        logger.error('FATAL ERROR')
        # print('setting.yaml (%s) is invalid...' % sys.argv[1])
        print('FATAL ERROR. EXIT WITH STATUS -1')
        sys.exit(-1)

if __name__ == '__main__':
    main()


