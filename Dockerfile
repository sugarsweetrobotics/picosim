FROM --platform=linux/amd64 python:3.13-slim-trixie

RUN apt update && apt-get install git vim emacs curl less -y && apt clean
RUN apt update && apt-get install python3 python3-dev python3-pip  -y && apt clean


RUN bash -c 'python3 -m pip install -U pip'
RUN bash -c 'python3 -m pip install \
PyYaml==6.0.3 \
uvicorn==0.37.0 \
fastapi==0.118.0 \
python-multipart==0.0.20 \
pyproj==3.7.2 \
colorlog==6.9.0 \
coloredlogs==15.0.1 \
'

WORKDIR /root/
RUN bash -c 'git clone https://github.com/sugarsweetrobotics/picosim'
RUN bash -c 'echo "#!/bin/bash" > /usr/local/bin/entry-point.sh'
RUN bash -c 'echo "cd /root/picosim;" >> /usr/local/bin/entry-point.sh'
RUN bash -c 'echo "python3 main.py" >> /usr/local/bin/entry-point.sh'
RUN bash -c 'chmod +x /usr/local/bin/entry-point.sh'


# python3-numpy python3-yaml python3-uvicorn python3-opencv python3-fastapi python3-multipart python3-pyproj python3-colorlog python3-coloredlogs
