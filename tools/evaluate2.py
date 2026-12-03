#!/usr/bin/env python3
import sys, glob, re, os, csv, collections
import numpy as np
from functools import lru_cache
from multiprocessing import Pool
from evo.tools import file_interface
from evo.core import sync, metrics
from evo.core.trajectory import PoseTrajectory3D
from scipy.spatial.transform import Rotation as Rot

MODE = sys.argv[1] if len(sys.argv) > 1 else "origin"   # origin | umeyama
MAXN = int(sys.argv[2]) if len(sys.argv) > 2 else 20
FILT = os.environ.get("FILT")
PAT = re.compile(r"(Sequence\d)_(.+)_(\d+)\.tum$")
S, R = metrics.StatisticsType.rmse, metrics.PoseRelation

# Paper Table II: (APE_t[m], APE_r[deg], RPE_t[m], RPE_r[deg])
PAPER = {
 "Sequence_param_noTC": {   # EKF-RIO (no temporal calibration)
  "Sequence1": (0.985, 1.872, 0.264, 1.230), "Sequence2": (2.269, 2.161, 0.136, 1.414),
  "Sequence3": (1.368, 2.331, 0.167, 1.347), "Sequence4": (1.737, 25.885, 0.118, 4.074),
  "Sequence5": (2.375, 7.702, 0.122, 1.600), "Sequence6": (1.267, 17.907, 0.117, 2.828),
  "Sequence7": (2.757, 10.092, 0.116, 1.863)},
 "Sequence_param": {        # EKF-RIO-TC (proposed)
  "Sequence1": (0.646, 0.935, 0.132, 0.774), "Sequence2": (0.587, 1.650, 0.064, 0.774),
  "Sequence3": (0.414, 1.140, 0.088, 0.613), "Sequence4": (0.610, 3.099, 0.057, 0.944),
  "Sequence5": (1.150, 1.304, 0.069, 0.814), "Sequence6": (0.661, 2.551, 0.051, 0.809),
  "Sequence7": (1.596, 6.039, 0.057, 1.365)}}

ROFF = os.environ.get("ROFF")   # body-frame offset, rotvec in degrees, e.g. "1.59,0.76,-0.42"
TAG = ("_off" if ROFF else "") + ("_f" if os.environ.get("FILT") else "")

@lru_cache(maxsize=None)
def load_gt(seq):
    gt = file_interface.read_tum_trajectory_file(f"/data/gt/{seq}_gt.tum")
    if not ROFF: return gt
    ro = Rot.from_rotvec(np.radians([float(x) for x in ROFF.split(",")]))
    Rg = Rot.from_matrix(np.array([T[:3, :3] for T in gt.poses_se3]))
    q = (Rg * ro.inv()).as_quat()           # xyzw
    return PoseTrajectory3D(gt.positions_xyz, q[:, [3, 0, 1, 2]], gt.timestamps)

def evaluate(f):
    seq, cfg, idx = PAT.search(f).groups()
    try:
        gt, est = sync.associate_trajectories(load_gt(seq),
                    file_interface.read_tum_trajectory_file(f), 0.02)
        if MODE == "umeyama": est.align(gt)
        else: est.align_origin(gt)
        out = []
        for rel in (R.translation_part, R.rotation_angle_deg):
            m = metrics.APE(rel); m.process_data((gt, est)); out.append(m.get_statistic(S))
        for rel in (R.translation_part, R.rotation_angle_deg):
            m = metrics.RPE(rel, 10.0, metrics.Unit.meters, 0.1, False)
            m.process_data((gt, est)); out.append(m.get_statistic(S))
        return cfg, seq, int(idx), out
    except Exception:
        return cfg, seq, int(idx), None

if __name__ == "__main__":
    files = [f for f in sorted(glob.glob("/data/est/*.tum"))
             if PAT.search(f) and int(PAT.search(f).group(3)) <= MAXN and (not FILT or re.search(FILT, f))]
    with Pool(min(8, os.cpu_count() or 1)) as p:
        results = p.map(evaluate, files)
    res, bad = collections.defaultdict(list), 0
    with open(f"/data/results_{MODE}{TAG}.csv", "w") as fh:
        w = csv.writer(fh); w.writerow(["config","seq","run","APE_t","APE_r","RPE_t","RPE_r"])
        for cfg, seq, idx, out in results:
            if out is None: bad += 1; continue
            res[(cfg, seq)].append(out); w.writerow([cfg, seq, idx] + [f"{x:.5f}" for x in out])
    print(f"alignment={MODE}  runs per sequence<={MAXN}  failed={bad}   [paper value in brackets]")
    names = ["APE_t", "APE_r", "RPE_t", "RPE_r"]
    for (cfg, seq), v in sorted(res.items()):
        a = np.array(v); ref = PAPER.get(cfg, {}).get(seq)
        cells = [f"{names[k]} {a[:,k].mean():6.3f}±{a[:,k].std():5.3f}" +
                 (f" [{ref[k]:.3f}]" if ref else "") for k in range(4)]
        print(f"{cfg:46s}{seq:10s}n={len(a):3d}  " + "   ".join(cells))
