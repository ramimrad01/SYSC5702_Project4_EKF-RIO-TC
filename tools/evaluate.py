#!/usr/bin/env python3
import sys, glob, re, collections, numpy as np
from evo.tools import file_interface
from evo.core import sync, metrics

mode = sys.argv[1] if len(sys.argv) > 1 else "umeyama"   # umeyama | origin
pat = re.compile(r"(Sequence\d)_(.+)_(\d+)\.tum$")
S, R = metrics.StatisticsType.rmse, metrics.PoseRelation

def evaluate(gt_f, est_f):
    gt = file_interface.read_tum_trajectory_file(gt_f)
    est = file_interface.read_tum_trajectory_file(est_f)
    gt, est = sync.associate_trajectories(gt, est, 0.02)
    if mode == "umeyama": est.align(gt)
    elif mode == "origin": est.align_origin(gt)
    out = []
    for rel in (R.translation_part, R.rotation_angle_deg):
        m = metrics.APE(rel); m.process_data((gt, est)); out.append(m.get_statistic(S))
    for rel in (R.translation_part, R.rotation_angle_deg):
        m = metrics.RPE(rel, 10.0, metrics.Unit.meters, 0.1, False)
        m.process_data((gt, est)); out.append(m.get_statistic(S))
    return out

res = collections.defaultdict(list)
for f in sorted(glob.glob("/data/est/*.tum")):
    m = pat.search(f)
    if not m: continue
    seq, cfg, _ = m.groups()
    try: res[(cfg, seq)].append(evaluate(f"/data/gt/{seq}_gt.tum", f))
    except Exception as e: print("skip", f, e)

print(f"alignment: {mode}")
print(f"{'config':22s}{'seq':10s}{'n':>4s}  APE_t[m]     APE_r[deg]   RPE_t[m]     RPE_r[deg]")
for (cfg, seq), v in sorted(res.items()):
    a = np.array(v)
    print(f"{cfg:22s}{seq:10s}{len(a):4d}  " + "  ".join(f"{x:5.3f}±{s:5.3f}" for x, s in zip(a.mean(0), a.std(0))))
