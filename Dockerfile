# FROM arm64v8/ros:jazzy
FROM --platform=linux/amd64 python:3.12-slim-bullseye

RUN apt update && apt-get install git vim emacs curl less -y && apt clean
RUN apt update && apt-get install python3 python3-dev python3-pip python3-numpy python3-opencv python3-fastapi -y && apt clean
# WORKDIR /usr/share/bash-completion/completions

WORKDIR /code/
COPY requirements.txt /code/
RUN bash -c 'python3 -m pip install -U pip'
RUN bash -c 'python3 -m pip install -r requirements.txt'