#!/usr/bin/env python3
import csv, os, re, collections
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial.transform import Rotation as Rot

DATA, REPO, OUT = "/data", "/repo", "/data/figs"
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.size": 7, "axes.titlesize": 7, "legend.fontsize": 6, "axes.grid": True,
                     "grid.alpha": 0.3, "lines.linewidth": 1.0})
KEYS, SEQS = ("APE_t", "APE_r", "RPE_t", "RPE_r"), range(1, 8)
PAPER = {
 "Sequence_param_noTC": [(0.985,1.872,0.264,1.230),(2.269,2.161,0.136,1.414),(1.368,2.331,0.167,1.347),
   (1.737,25.885,0.118,4.074),(2.375,7.702,0.122,1.600),(1.267,17.907,0.117,2.828),(2.757,10.092,0.116,1.863)],
 "Sequence_param": [(0.646,0.935,0.132,0.774),(0.587,1.650,0.064,0.774),(0.414,1.140,0.088,0.613),
   (0.610,3.099,0.057,0.944),(1.150,1.304,0.069,0.814),(0.661,2.551,0.051,0.809),(1.596,6.039,0.057,1.365)]}

def load(path):
    d = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in csv.DictReader(open(path)):
        d[r["config"]][int(r["seq"][-1])].append([float(r[k]) for k in KEYS])
    return d

def save(fig, name):
    fig.savefig(f"{OUT}/{name}.pdf", bbox_inches="tight"); fig.savefig(f"{OUT}/{name}.png", dpi=300, bbox_inches="tight")
    plt.close(fig); print("wrote", name)

# ---- Fig A: baseline reproduction vs paper
B = load(f"{REPO}/results/baseline/results_origin_off.csv")
fig, ax = plt.subplots(1, 2, figsize=(7.16, 2.3)); x = np.arange(1, 8)
for a, (ki, t) in zip(ax, [(0, "APE translation [m]"), (3, "RPE rotation, 10 m [deg]")]):
    for j, (cfg, lab, c) in enumerate([("Sequence_param_noTC", "ours, TC off", "#d95f02"), ("Sequence_param", "ours, TC on", "#1f77b4")]):
        m = [np.mean(B[cfg][s], axis=0)[ki] for s in SEQS]; sd = [np.std(B[cfg][s], axis=0)[ki] for s in SEQS]
        a.bar(x + (j - 0.5) * 0.38, m, 0.36, yerr=sd, color=c, label=lab, capsize=1.5)
        a.plot(x + (j - 0.5) * 0.38, [PAPER[cfg][s - 1][ki] for s in SEQS], "k_", ms=7, mew=1.5, label="paper" if j == 0 else None)
    a.set_title(t); a.set_xlabel("sequence")
ax[0].legend(); save(fig, "fig_baseline")

# ---- Fig B: trajectories (start-anchored, top view)
def tum(p): d = np.loadtxt(p); return d[:, 0], d[:, 1:4], d[:, 4:8]
def aligned(gt_f, est_f):
    tg, pg, qg = tum(gt_f); te, pe, qe = tum(est_f)
    i = np.argmin(abs(tg - te[0])); Ra = Rot.from_quat(qg[i]) * Rot.from_quat(qe[0]).inv()
    pe2 = Ra.apply(pe) + (pg[i] - Ra.apply(pe[0]))
    return pg[tg >= te[0], :2], pe2[:, :2]
fig, ax = plt.subplots(1, 3, figsize=(7.16, 2.4))
for a, n in zip(ax, (1, 4, 7)):
    g, e_on = aligned(f"{DATA}/gt/Sequence{n}_gt.tum", f"{DATA}/est/Sequence{n}_Sequence_param_F_L0_1.tum")
    _, e_off = aligned(f"{DATA}/gt/Sequence{n}_gt.tum", f"{DATA}/est/Sequence{n}_Sequence_param_noTC_1.tum")
    a.plot(g[:, 0], g[:, 1], "k--", label="ground truth"); a.plot(e_off[:, 0], e_off[:, 1], color="#d95f02", label="TC off")
    a.plot(e_on[:, 0], e_on[:, 1], color="#1f77b4", label="TC on"); a.set_aspect("equal"); a.set_title(f"Sequence {n}")
    a.set_xlabel("x [m]")
ax[0].set_ylabel("y [m]"); ax[0].legend(); save(fig, "fig_traj")

# ---- Fig C: robustness to extrinsic error
M = load(f"{DATA}/merged_off.csv")
CF = [("Sequence_param_F", "baseline (no ext. estimation)", "#555555"),
      ("Sequence_param_ext_wide_F_imp1orig", "original Jacobian", "#e7298a"),
      ("Sequence_param_ext_wide_F_imp1", "corrected Jacobian (imp. 1)", "#1b9e77"),
      ("Sequence_param_ext_mid_F_imp2", "gated, mid prior", "#7570b3")]
def agg(cfg, ki):
    v = [np.mean(M[cfg][s], axis=0)[ki] for s in SEQS]; return np.mean(v), np.std(v)
fig, ax = plt.subplots(1, 2, figsize=(7.16, 2.4))
for a, (ki, t) in zip(ax, [(0, "APE translation [m]"), (2, "RPE translation, 10 m [m]")]):
    for j, (stem, lab, c) in enumerate(CF):
        for l, L in enumerate(("L0", "L3")):
            m, sd = agg(f"{stem}_{L}", ki)
            a.bar(l + (j - 1.5) * 0.2, m, 0.19, yerr=sd, color=c, capsize=1.5, label=lab if l == 0 else None)
    a.set_xticks([0, 1]); a.set_xticklabels(["nominal extrinsics", "10 deg / 15 cm error"]); a.set_yscale("log"); a.set_title(t)
ax[0].legend(loc="upper left"); save(fig, "fig_robust")

# ---- Fig D: extrinsic and time-offset convergence
conv = collections.defaultdict(dict)
pat = re.compile(r"^(\S+)\s+(L\d)\s+\(\d+, \d+\)\s+Sequence(\d)\s+(\S+)\s+(\S+)\s+(\S+)\s*$")
for line in open(f"{DATA}/final_converge.txt"):
    m = pat.match(line)
    if m: cfg, L, s, td, rot, tr = m.groups(); conv[(cfg, L)][int(s)] = (float(td), float(rot), float(tr))
SER = [("Sequence_param_ext_wide_F_imp1", "L0", "imp. 1, nominal", "#1b9e77", ""), ("Sequence_param_ext_wide_F_imp1", "L3", "imp. 1, 10 deg / 15 cm", "#1b9e77", "//"),
       ("Sequence_param_ext_mid_F_imp2", "L0", "gated, nominal", "#7570b3", ""), ("Sequence_param_ext_mid_F_imp2", "L3", "gated, 10 deg / 15 cm", "#7570b3", "//")]
fig, ax = plt.subplots(1, 3, figsize=(7.16, 2.3))
for a, (idx, t) in zip(ax, [(1, "rotation error vs nominal [deg]"), (2, "translation error vs nominal [cm]"), (0, "estimated t_d [s]")]):
    for j, (cfg, L, lab, c, h) in enumerate(SER):
        a.bar(np.arange(1, 8) + (j - 1.5) * 0.2, [conv[(cfg, L)][s][idx] for s in SEQS], 0.19, color=c, hatch=h, label=lab)
    a.set_title(t); a.set_xlabel("sequence")
ax[0].axhline(10, color="k", ls=":", lw=0.8); ax[1].axhline(15, color="k", ls=":", lw=0.8)
ax[0].legend(fontsize=5); save(fig, "fig_converge")

# ---- Fig E: deterministic IRLS vs the RANSAC run distribution
I = load(f"{DATA}/irls_off.csv"); R = M["Sequence_param_F_L0"]
fig, ax = plt.subplots(1, 2, figsize=(7.16, 2.3))
for a, (ki, t) in zip(ax, [(0, "APE translation [m]"), (2, "RPE translation, 10 m [m]")]):
    a.boxplot([[r[ki] for r in R[s]] for s in SEQS], positions=list(SEQS), widths=0.5, showfliers=False, medianprops={"color": "k"})
    for stem, lab, mk in [("irls1s0", "Huber", "o"), ("irls1s1", "Huber+SNR", "s"), ("irls2s0", "Cauchy", "^"), ("irls2s1", "Cauchy+SNR", "D")]:
        a.plot(list(SEQS), [np.mean(I[f"Sequence_param_F_{stem}_L0"][s], axis=0)[ki] for s in SEQS], mk, ms=3, ls="", label=lab)
    a.set_title(t); a.set_xlabel("sequence (box: 100 RANSAC runs)")
ax[0].legend(ncol=2); save(fig, "fig_irls")
