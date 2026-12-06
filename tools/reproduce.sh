#!/usr/bin/env bash
# Reproduce the evaluation inside the Docker container (see docker/run.sh).
#   tools/reproduce.sh quick   5 runs per stochastic configuration (about 15-20 min including the build)
#   tools/reproduce.sh full    100 runs per configuration (about 5 h)
set -e
MODE=${1:-quick}; if [ "$MODE" = full ]; then N=100; else N=5; fi
REPO=/ws/src/EKF-RIO-TC; TOOLS=$REPO/tools
ALL="Sequence1 Sequence2 Sequence3 Sequence4 Sequence5 Sequence6 Sequence7"
source /opt/ros/noetic/setup.bash
git config --global --add safe.directory '*'
mkdir -p /data/est /data/logs /data/gt

echo "== 1/5 apply the radar_ego_velocity_estimator patch (adds the IRLS option; default behaviour unchanged)"
cd $REPO/reve
if git apply --check $TOOLS/reve_irls.patch 2>/dev/null; then git apply $TOOLS/reve_irls.patch && echo applied; else echo "already applied (or not applicable)"; fi

echo "== 2/5 build"
cd /ws && catkin build > /data/logs/build.log 2>&1 || { tail -30 /data/logs/build.log; exit 1; }
source /ws/devel/setup.bash

echo "== 3/5 scripts and ground truth"
cp $TOOLS/*.py $TOOLS/*.sh $TOOLS/bagparams.yaml /data/ && chmod +x /data/*.sh
python3 /data/extract_gt.py 2>/dev/null | tail -2

echo "== 4/5 runs ($MODE: $N runs per stochastic configuration)"
/data/run_batch.sh "$ALL" Sequence_param $N 1             # baseline, temporal calibration on
/data/run_batch.sh "$ALL" Sequence_param_noTC $N 1        # baseline, temporal calibration off
for L in L0 L3; do
  EXT=Sequence_extrinsic_$L TAG=_F_$L /data/run_batch.sh "$ALL" Sequence_param $N 1                                   # baseline vs extrinsic error
  JACMODE=1 EXT=Sequence_extrinsic_$L TAG=_F_imp1_$L /data/run_batch.sh "$ALL" Sequence_param_ext_wide $N 1           # improvement 1
done
IRLS=2 SNRW=1 EXT=Sequence_extrinsic_L0 TAG=_F_irls2s1_L0 /data/run_batch.sh "$ALL" Sequence_param 1 1                 # improvement 2 (deterministic, 1 run)
if [ "$MODE" = full ]; then
  for L in L0 L3; do
    JACMODE=0 EXT=Sequence_extrinsic_$L TAG=_F_imp1orig_$L /data/run_batch.sh "$ALL" Sequence_param_ext_wide $N 1     # ablation: original Jacobian
    JACMODE=1 GATEW=0.52 EXT=Sequence_extrinsic_$L TAG=_F_imp2_$L /data/run_batch.sh "$ALL" Sequence_param_ext_mid $N 1   # ablation: gated estimation
  done
fi

echo "== 5/5 evaluation (RANSAC is random: small differences from the stored results are expected)"
cd /data
ROFF="1.59,0.76,-0.42" python3 /data/evaluate2.py origin $N 2>/dev/null | tee /data/reproduce_table_offset_corrected.txt
python3 /data/evaluate2.py origin $N 2>/dev/null > /data/reproduce_table_raw.txt
python3 /data/summ_final.py /data/results_origin_off.csv 2>/dev/null | tee /data/reproduce_summary_offset_corrected.txt
echo "DONE. Tables: /data/reproduce_*.txt  per-run CSVs: /data/results_origin*.csv"
