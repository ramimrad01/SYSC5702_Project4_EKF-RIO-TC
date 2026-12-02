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
# model: R_gt = R_W * R_est * R_off
Rw0 = Rot.mean(Rg * Re.inv())
e0 = ((Rw0.inv() * Rg).inv() * Re).magnitude()
Roff = Rot.identity()
for _ in range(30):
    Rw = Rot.mean(Rg * Roff.inv() * Re.inv())
    Roff = Rot.mean(Re.inv() * Rw.inv() * Rg)
Rg_adj = Rw.inv() * Rg * Roff.inv()
e1 = (Rg_adj.inv() * Re).magnitude()
rms = lambda x: np.degrees(np.sqrt(np.mean(x**2)))
print(f"APE-rot RMSE, world alignment only : {rms(e0):.3f} deg")
print(f"APE-rot RMSE, + constant body offset: {rms(e1):.3f} deg")
print(f"estimated body offset: {np.degrees(Roff.as_rotvec()).round(2)} deg (norm {np.degrees(Roff.magnitude()):.2f})")
pos = est.positions_xyz
s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pos, axis=0), axis=1))]
j = np.searchsorted(s, s + 10.0); ok = j < len(s); i = np.where(ok)[0]; j = j[ok]
def rpe(Rg_):
    return rms(((Rg_[i].inv() * Rg_[j]).inv() * (Re[i].inv() * Re[j])).magnitude())
print(f"RPE-rot (10 m) RMSE: raw GT {rpe(Rg):.3f} deg | offset-compensated {rpe(Rg * Roff.inv()):.3f} deg")
