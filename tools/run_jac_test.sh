#!/usr/bin/env bash
SEQS=${1:-"Sequence1 Sequence4 Sequence7"}; N=${2:-20}
for J in 1 2; do for L in L0 L3; do
  JACMODE=$J EXT=Sequence_extrinsic_$L TAG=_J${J}_$L /data/run_batch.sh "$SEQS" Sequence_param_ext_wide $N
done; done
