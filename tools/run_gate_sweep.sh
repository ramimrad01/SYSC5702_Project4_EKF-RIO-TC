#!/usr/bin/env bash
SEQS="Sequence1 Sequence4 Sequence7"; N=${1:-20}
G50=$(python3 /data/imu_rates.py 50 2>/dev/null); G75=$(python3 /data/imu_rates.py 75 2>/dev/null)
echo "gates: p50=$G50 p75=$G75"
for L in L0 L3; do for PRI in wide mid; do for G in 0 $G50 $G75; do
  [ "$PRI" = wide ] && [ "$G" = 0 ] && continue
  JACMODE=1 GATEW=$G EXT=Sequence_extrinsic_$L TAG=_J1_${PRI}_g${G}_$L /data/run_batch.sh "$SEQS" Sequence_param_ext_$PRI $N
done; done; done
echo ALLDONE
