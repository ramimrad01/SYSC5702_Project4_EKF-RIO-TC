#!/usr/bin/env bash
P=~/projects/SYSC5702/Project4
xhost +local:docker >/dev/null 2>&1 || true
docker run -it --rm --name ekfrio --net=host \
  -e DISPLAY=$DISPLAY -e QT_X11_NO_MITSHM=1 \
  -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
  -v $P/ekf-rio-tc:/ws/src/EKF-RIO-TC \
  -v $P/data:/data \
  -v ekfrio_build:/ws/build -v ekfrio_devel:/ws/devel -v ekfrio_logs:/ws/logs \
  ekfrio:noetic bash
