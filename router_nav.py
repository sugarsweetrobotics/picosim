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
    app.include_router(router, prefix='/api/nav')
    simulator = pico_simulator
