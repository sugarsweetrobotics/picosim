#!/usr/bin/env python
# encoding: utf-8

from dataclasses import asdict
from gc import get_debug
import sys, os, traceback

from typing import List
import uvicorn
from pydantic import BaseModel
from fastapi import FastAPI, APIRouter, Request
from fastapi.responses import JSONResponse

from picosim.projection_manager import Velocity2D
from picosim.robot import PicoRobot
from picosim.simulator import PicoSimulator

router = APIRouter()

simulator: PicoSimulator = None

def setup_routes(app: FastAPI, pico_simulator: PicoSimulator):
    global router, simulator
    app.include_router(router, prefix='/api/robot')
    simulator = pico_simulator

@router.get("/info.json")
def api_get_robot_info(req: Request, robot_index:int):
    try:
        robot = simulator.robot(robot_index)
        return JSONResponse(content=(robot.get_info()))
    except Exception as e:
        traceback.print_exc()
        return JSONResponse(content={'error': str(e)}, status_code=500)

class VelocityCmd(BaseModel):
    x: float
    y: float
    theta: float

@router.put("/target_velocity.json")
def api_put_velocity(cmd: VelocityCmd, robot_index:int):
    try:
        robot = simulator.robot(robot_index)
        robot.set_target_velocity(Velocity2D(x=cmd.x, y=cmd.y, theta=cmd.theta))
        return JSONResponse(content={'result': 'OK'})
    except Exception as e:
        traceback.print_exc()
        return JSONResponse(content={"result": f"Error. Exception({str(e)})"})

cwd = os.path.join(os.path.dirname(__file__), '..');



@router.get("/path.json")
def api_get_path_info(req: Request, robot_index: int=0):
    try:
        path = simulator.robot(robot_index).get_path()
        if path is None:
            return JSONResponse(content={
                "waypoints": []
            })
        return JSONResponse(content=asdict(path))
    except Exception as e:
        traceback.print_exc()
        return JSONResponse(content={'error': str(e)}, status_code=500)


class NavGPSPoint(BaseModel):
    longitude: float
    latitude: float
    azimuth: float

class NavWaypoint(BaseModel):
    point: NavGPSPoint

class NavPath(BaseModel):
    waypoints: List[NavWaypoint]

@router.put("/path.json")
def api_put_path_info(nav_path: NavPath, robot_index: int=0):
    try:
        from picosim.path import Path
        path = Path.from_dict(nav_path.model_dump())
        simulator.robot(robot_index).set_path(path)
        if path is None:
            return JSONResponse(content={})
        return JSONResponse(content=asdict(path))
    except Exception as e:
        traceback.print_exc()
        return JSONResponse(content={'error': str(e)}, status_code=500)