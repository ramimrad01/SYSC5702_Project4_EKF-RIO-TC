#!/usr/bin/env python3
import sys, numpy as np
from scipy.spatial.transform import Rotation as Rot
from evo.tools import file_interface
from evo.core import sync
seq = sys.argv[1] if len(sys.argv) > 1 else "Sequence1"
cfg = sys.argv[2] if len(sys.argv) > 2 else "Sequence_param"
idx = sys.argv[3] if len(sys.argv) > 3 else "1"
gt = file_interface.read_tum_trajectory_file(f"/data/gt/{seq}_gt.tum")
est = file_interface.read_tum_trajectory_file(f"/data/est/{seq}_{cfg}_{idx}.tum")
gt, est = sync.associate_trajectories(gt, est, 0.02)
Rg = Rot.from_matrix(np.array([T[:3, :3] for T in gt.poses_se3]))
Re = Rot.from_matrix(np.array([T[:3, :3] for T in est.poses_se3]))
pg, pe = gt.positions_xyz, est.positions_xyz
Roff = Rot.identity()
for _ in range(30):
    Rw = Rot.mean(Rg * Roff.inv() * Re.inv())
    Roff = Rot.mean(Re.inv() * Rw.inv() * Rg)
# p_gt_i - Rw p_est_i = t + Rg_i * l   (t: world offset, l: lever arm in GT body frame)
N = len(pg)
A = np.concatenate([np.tile(np.eye(3), (N, 1, 1)), Rg.as_matrix()], axis=2).reshape(3 * N, 6)
b = (pg - Rw.apply(pe)).reshape(-1)
sol = np.linalg.lstsq(A, b, rcond=None)[0]
l = sol[3:]
s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pe, axis=0), axis=1))]
j = np.searchsorted(s, s + 10.0); ok = j < len(s); i = np.where(ok)[0]; j = j[ok]
def rpe_t(Rb, p):
    dg = Rb[i].inv().apply(p[j] - p[i]); de = Re[i].inv().apply(pe[j] - pe[i])
    return np.sqrt(np.mean(np.sum((dg - de) ** 2, axis=1)))
print(f"{seq}: lever arm [cm] = {(l*100).round(1)}  (norm {np.linalg.norm(l)*100:.1f})")
print(f"  RPE_t(10m) raw {rpe_t(Rg, pg):.3f} | rot-offset only {rpe_t(Rg*Roff.inv(), pg):.3f} | rot+lever {rpe_t(Rg*Roff.inv(), pg - Rg.apply(l)):.3f} m")
