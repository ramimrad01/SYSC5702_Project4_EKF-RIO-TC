#!/usr/bin/env bash
ALL="Sequence1 Sequence2 Sequence3 Sequence4 Sequence5 Sequence6 Sequence7"
echo "start $(date)"
for L in L0 L3; do
  JACMODE=0 EXT=Sequence_extrinsic_$L TAG=_F_imp1orig_$L /data/run_batch.sh "$ALL" Sequence_param_ext_wide 100 1
done
for k in 1 2 3 4 5 6 7; do
  EXT=Sequence_extrinsic_loo_$k TAG=_F_loo /data/run_batch.sh "Sequence$k" Sequence_param 100 1
done
echo "runs finished $(date)"
FILT="_F_imp1orig|_F_loo" ROFF="1.59,0.76,-0.42" python3 /data/evaluate2.py origin 100 > /dev/null 2>&1
cp /data/results_origin_off_f.csv /data/extras_off.csv
FILT="_F_imp1orig|_F_loo" python3 /data/evaluate2.py origin 100 > /dev/null 2>&1
cp /data/results_origin_f.csv /data/extras_raw.csv
echo "EVALUATION DONE $(date)"
