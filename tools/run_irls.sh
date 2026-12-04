#!/usr/bin/env bash
ALL="Sequence1 Sequence2 Sequence3 Sequence4 Sequence5 Sequence6 Sequence7"
for M in 1 2; do for S in 0 1; do
  IRLS=$M SNRW=$S EXT=Sequence_extrinsic_L0 TAG=_F_irls${M}s${S}_L0 /data/run_batch.sh "$ALL" Sequence_param 3 1
done; done
echo IRLSDONE
