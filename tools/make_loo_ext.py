#!/usr/bin/env python3
import glob, re, numpy as np
from scipy.spatial.transform import Rotation as Rot
CD = "/ws/src/EKF-RIO-TC/ekf_rio_tc/config/sequence"
src = open(f"{CD}/Sequence_extrinsic.yaml").read()
g = lambda k: float(re.search(rf"^{k}:\s*([-\d.eE+]+)", src, re.M).group(1))
p0 = np.array([g(f"p_RinI_{a}") for a in "xyz"])
R0 = Rot.from_quat([g("q_RtoI_x"), g("q_RtoI_y"), g("q_RtoI_z"), g("q_RtoI_w")])
mean_rot = lambda L: Rot.from_quat(np.array([r.as_quat() for r in L])).mean()
runs = {}
for f in glob.glob("/data/est/Sequence[1-7]_Sequence_param_ext_wide_F_imp1_L0_*.tum.state"):
    s = int(re.search(r"/Sequence(\d)_", f).group(1))
    d = np.loadtxt(f)
    if d.ndim < 2 or len(d) < 10: continue
    t = d[-max(5, len(d) // 10):]
    runs.setdefault(s, []).append((Rot.from_quat(t[:, [6, 7, 8, 5]]).mean(), t[:, 2:5].mean(0)))
seqR = {s: mean_rot([r for r, _ in v]) for s, v in runs.items()}
seqP = {s: np.mean([p for _, p in v], axis=0) for s, v in runs.items()}
allR = mean_rot(list(seqR.values()))
print("runs per sequence:", {s: len(v) for s, v in sorted(runs.items())})
print("per-sequence estimate: from nominal [deg] | from pooled mean [deg] | translation from nominal [cm]")
for s in sorted(seqR):
    print(f"  Seq{s}: {np.degrees((R0.inv()*seqR[s]).magnitude()):5.2f} | {np.degrees((allR.inv()*seqR[s]).magnitude()):5.2f} | {np.linalg.norm(seqP[s]-p0)*100:5.2f}")
for k in range(1, 8):
    oth = [s for s in sorted(seqR) if s != k]
    Rk = mean_rot([seqR[s] for s in oth]); pk = np.mean([seqP[s] for s in oth], axis=0)
    qx, qy, qz, qw = Rk.as_quat()
    if qw < 0: qx, qy, qz, qw = -qx, -qy, -qz, -qw
    out = src
    for key, v in zip("wxyz", [qw, qx, qy, qz]):
        out = re.sub(rf"^q_RtoI_{key}:.*$", f"q_RtoI_{key}: {v:.9f}", out, flags=re.M)
    for key, v in zip("xyz", pk):
        out = re.sub(rf"^p_RinI_{key}:.*$", f"p_RinI_{key}: {v:.6f}", out, flags=re.M)
    open(f"{CD}/Sequence_extrinsic_loo_{k}.yaml", "w").write(out)
    print(f"fold {k}: transferred extrinsic differs from nominal by {np.degrees((R0.inv()*Rk).magnitude()):.2f} deg, {np.linalg.norm(pk-p0)*100:.2f} cm")
