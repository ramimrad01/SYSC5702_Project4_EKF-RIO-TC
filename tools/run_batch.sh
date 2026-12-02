#!/usr/bin/env bash
# usage: run_batch.sh "<seqs>" "<configs>" <N> [first_index]
source /ws/devel/setup.bash
SEQS=${1:-"Sequence1"}; CFGS=${2:-"Sequence_param"}; N=${3:-3}; S=${4:-1}
CD=/ws/src/EKF-RIO-TC/ekf_rio_tc/config/sequence
BAGS=/ws/src/EKF-RIO-TC/ekf_rio_tc/datasets
mkdir -p /data/est /data/logs
pgrep -x rosmaster >/dev/null || { roscore >/dev/null 2>&1 & sleep 4; }
for cfg in $CFGS; do
  rosparam delete /ekf_rio_tc 2>/dev/null
  rosparam load $CD/$cfg.yaml /ekf_rio_tc
  rosparam load $CD/${EXT:-Sequence_extrinsic}.yaml /ekf_rio_tc
  rosparam load /data/bagparams.yaml /ekf_rio_tc
  for seq in $SEQS; do
    rosparam set /ekf_rio_tc/rosbag_path $BAGS/$seq.bag
    for i in $(seq $S $((S+N-1))); do
      rosparam set /ekf_rio_tc/export_path /data/est/${seq}_${cfg}_$i.tum
      timeout 60 rosrun ekf_rio_tc rosbag_node __name:=ekf_rio_tc > /data/logs/${seq}_${cfg}_$i.log 2>&1
    done
    echo "$cfg $seq done"
  done
done
