#!/usr/bin/env bash
for L in L0 L3; do for V in rot5 rot25; do
  JACMODE=1 EXT=Sequence_extrinsic_$L TAG=_J1_${V}_$L /data/run_batch.sh "Sequence1 Sequence4 Sequence7" Sequence_param_ext_$V 20
done; done
echo ALLDONE
