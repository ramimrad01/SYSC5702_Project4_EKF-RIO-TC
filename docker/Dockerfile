FROM ros:noetic-perception
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential git cmake nano wget \
      python3-pip python3-catkin-tools python3-rosdep python3-osrf-pycommon \
      libeigen3-dev gfortran liblapack-dev libblas-dev ros-noetic-rviz \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install --no-cache-dir numpy scipy matplotlib pyyaml evo

WORKDIR /ws
RUN mkdir -p src \
 && git clone https://github.com/catkin/catkin_simple.git src/catkin_simple \
 && bash -c "source /opt/ros/noetic/setup.bash && catkin init \
    && catkin config --extend /opt/ros/noetic \
       --cmake-args -DCMAKE_BUILD_TYPE=Release"

RUN echo "source /opt/ros/noetic/setup.bash" >> /root/.bashrc \
 && echo "[ -f /ws/devel/setup.bash ] && source /ws/devel/setup.bash" >> /root/.bashrc
# --- OpenVINS evaluation tools (ov_eval), separate workspace ---
RUN apt-get update && apt-get install -y --no-install-recommends python3-dev python3-numpy \
    && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /ov_ws/src && git clone --depth 1 https://github.com/rpng/open_vins.git /ov_ws/src/open_vins \
 && cd /ov_ws && rosdep install --from-paths src/open_vins/ov_core src/open_vins/ov_eval --ignore-src -r -y \
 && bash -c "source /opt/ros/noetic/setup.bash && cd /ov_ws && catkin init \
    && catkin config --extend /opt/ros/noetic --cmake-args -DCMAKE_BUILD_TYPE=Release \
    && catkin build ov_eval"
RUN echo "[ -f /ov_ws/devel/setup.bash ] && source /ov_ws/devel/setup.bash" >> /root/.bashrc
CMD ["bash"]
