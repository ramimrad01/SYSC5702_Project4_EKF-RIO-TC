#!/usr/bin/env bash
ALL="Sequence1 Sequence2 Sequence3 Sequence4 Sequence5 Sequence6 Sequence7"
for S in 1 51; do            # round 1 = runs 1-50, round 2 = runs 51-100
  for L in L0 L3; do
    EXT=Sequence_extrinsic_$L TAG=_F_$L /data/run_batch.sh "$ALL" Sequence_param 50 $S
    JACMODE=1 EXT=Sequence_extrinsic_$L TAG=_F_imp1_$L /data/run_batch.sh "$ALL" Sequence_param_ext_wide 50 $S
    JACMODE=1 GATEW=0.52 EXT=Sequence_extrinsic_$L TAG=_F_imp2_$L /data/run_batch.sh "$ALL" Sequence_param_ext_mid 50 $S
  done
done
echo "ALLDONE $(date)"
