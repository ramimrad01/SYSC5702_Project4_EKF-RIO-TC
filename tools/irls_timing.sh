#!/usr/bin/env bash
# Compare the ego-velocity estimation time: RANSAC baseline (runs 1-20) vs IRLS Cauchy+SNR (runs 1-3).
# usage: tools/irls_timing.sh [log-dir]   (values come from the filter's built-in profiler, 0.01 ms resolution)
L=${1:-/data/logs}
avg() { cat "$@" 2>/dev/null | grep -h "estimate_radar_velocity:" | sed -E 's/.*mean_ms=([0-9.]+).*total_s=([0-9.]+).*/\1 \2/' | awk '{a+=$1;b+=$2;c++} END{if(c) printf "%.3f %.3f", a/c, b/c; else printf "NA NA"}'; }
printf "%-10s %14s %12s %14s %12s\n" sequence "RANSAC ms/call" "IRLS ms/call" "RANSAC s/run" "IRLS s/run"
for n in 1 2 3 4 5 6 7; do
  read ra rb <<< "$(avg $L/Sequence${n}_Sequence_param_F_L0_{1..20}.log)"
  read ia ib <<< "$(avg $L/Sequence${n}_Sequence_param_F_irls2s1_L0_{1..3}.log)"
  printf "%-10s %14s %12s %14s %12s\n" Sequence$n $ra $ia $rb $ib
done
