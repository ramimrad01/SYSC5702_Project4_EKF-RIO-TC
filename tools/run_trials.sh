#!/usr/bin/env bash
# usage: run_trials.sh <sequence> <config> <n_runs>
source /ws/devel/setup.bash
SEQ=${1:-Sequence1}; CFG=${2:-Sequence_param}; N=${3:-5}
for i in $(seq 1 $N); do
  LOG=/data/logs/${SEQ}_${CFG}_$i.log
  timeout 25 roslaunch ekf_rio_tc Sequence_rosbag.launch sequence:=$SEQ config:=$CFG tag:=$i > $LOG 2>&1
  echo "$SEQ $CFG run $i: $(grep 'Position Error 3D' $LOG | sed 's/^ *//')"
done
