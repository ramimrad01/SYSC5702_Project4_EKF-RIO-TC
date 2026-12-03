#!/usr/bin/env bash
echo "start $(date)"
/data/run_final.sh
echo "runs finished $(date)"
FILT="_F_" ROFF="1.59,0.76,-0.42" python3 /data/evaluate2.py origin 100 > /dev/null 2>&1
python3 /data/summ_final.py /data/results_origin_off_f.csv > /data/final_off.txt 2>&1
FILT="_F_" python3 /data/evaluate2.py origin 100 > /dev/null 2>&1
python3 /data/summ_final.py /data/results_origin_f.csv > /data/final_raw.txt 2>&1
python3 /data/ext_converge.py 2>/dev/null | grep "_F_" > /data/final_converge.txt
echo "EVALUATION DONE $(date)"
