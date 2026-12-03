#!/usr/bin/env python3
import glob, re, collections, numpy as np
from scipy.spatial.transform import Rotation as Rot
p0 = np.array([0.09, -0.01, -0.10]); q0 = (0.6532815, -0.2705981, 0.2705981, -0.6532815)
R0 = Rot.from_quat([q0[1], q0[2], q0[3], q0[0]])
INIT = {"L0": (0, 0), "L1": (3, 5), "L2": (6, 10), "L3": (10, 15)}
PAT = re.compile(r"(Sequence\d)_(.+)_(L\d)_(\d+)\.tum\.state$")
rows = collections.defaultdict(list)
for f in glob.glob("/data/est/*.tum.state"):
    m = PAT.search(f)
    if not m: continue
    seq, cfg, lvl, _ = m.groups()
    d = np.loadtxt(f)
    if d.ndim < 2 or len(d) < 10: continue
    t = d[-max(5, len(d) // 10):]
    q = t[:, 5:9].mean(0); q /= np.linalg.norm(q)
    R = Rot.from_quat([q[1], q[2], q[3], q[0]])
    rows[(cfg, lvl, seq)].append((t[:, 1].mean(), np.degrees((R0.inv() * R).magnitude()),
                                  np.linalg.norm(t[:, 2:5].mean(0) - p0) * 100))
print("final extrinsic error vs the nominal (manually calibrated) values; t_d in s")
print(f"{'config':44s}{'lvl':4s}{'init(deg,cm)':14s}{'seq':10s}   t_d     rot_err[deg]  trans_err[cm]")
for (cfg, lvl, seq), v in sorted(rows.items(), key=lambda kv: (kv[0][2], kv[0][0], kv[0][1])):
    a = np.array(v).mean(0)
    print(f"{cfg:44s}{lvl:4s}{str(INIT[lvl]):14s}{seq:10s} {a[0]:8.4f} {a[1]:12.2f} {a[2]:14.2f}")
