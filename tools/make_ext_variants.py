#!/usr/bin/env python3
import re, numpy as np
from scipy.spatial.transform import Rotation as Rot
CD = "/ws/src/EKF-RIO-TC/ekf_rio_tc/config/sequence"
src = open(f"{CD}/Sequence_extrinsic.yaml").read()
g = lambda k: float(re.search(rf"^{k}:\s*([-\d.eE+]+)", src, re.M).group(1))
p0 = np.array([g(f"p_RinI_{a}") for a in "xyz"])
q0 = [g(f"q_RtoI_{a}") for a in "wxyz"]
R0 = Rot.from_quat([q0[1], q0[2], q0[3], q0[0]])
axis = np.array([1.0, 1.0, 1.0]) / np.sqrt(3)       # rotation error axis (in radar frame)
dirp = np.array([1.0, -1.0, 1.0]) / np.sqrt(3)      # translation error direction
LEVELS = {"L0": (0.0, 0.0), "L1": (3.0, 0.05), "L2": (6.0, 0.10), "L3": (10.0, 0.15)}
for name, (deg, d) in LEVELS.items():
    qx, qy, qz, qw = (R0 * Rot.from_rotvec(np.radians(deg) * axis)).as_quat()
    if qw < 0: qx, qy, qz, qw = -qx, -qy, -qz, -qw
    p = p0 + d * dirp
    out = src
    for k, v in zip("wxyz", [qw, qx, qy, qz]):
        out = re.sub(rf"^q_RtoI_{k}:.*$", f"q_RtoI_{k}: {v:.9f}", out, flags=re.M)
    for k, v in zip("xyz", p):
        out = re.sub(rf"^p_RinI_{k}:.*$", f"p_RinI_{k}: {v:.6f}", out, flags=re.M)
    open(f"{CD}/Sequence_extrinsic_{name}.yaml", "w").write(out)
    print(name, f"{deg} deg, {d*100:.0f} cm")
