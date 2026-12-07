#!/usr/bin/env bash
SEQS=${1:-"Sequence1 Sequence4 Sequence7"}; N=${2:-20}
for L in L0 L1 L2 L3; do
  for CFG in Sequence_param Sequence_param_ext Sequence_param_ext_wide; do
    EXT=Sequence_extrinsic_$L TAG=_$L /data/run_batch.sh "$SEQS" "$CFG" $N
  done
done
