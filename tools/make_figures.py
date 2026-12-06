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
        a.plot(x + (j - 0.5) * 0.38, [PAPER[cfg][s - 1][ki] for s in SEQS], "D", color="#e41a1c", ms=3, mec="k", mew=0.4, ls="", label="paper (Table II)" if j == 0 else None)
    a.set_title(t); a.set_xlabel("sequence")
ax[0].set_ylim(0, 3.5); ax[0].legend(loc="upper left", ncol=3, fontsize=5.5); save(fig, "fig_baseline")

# ---- Fig B: position error over time (median and 10-90% band over runs 1-20, start-anchored)
def tum(p): d = np.loadtxt(p); return d[:, 0], d[:, 1:4], d[:, 4:8]
def err_curve(n, cfg, idx, grid):
    tg, pg, qg = tum(f"{DATA}/gt/Sequence{n}_gt.tum"); te, pe, qe = tum(f"{DATA}/est/Sequence{n}_{cfg}_{idx}.tum")
    i = np.argmin(abs(tg - te[0])); Ra = Rot.from_quat(qg[i]) * Rot.from_quat(qe[0]).inv()
    pe2 = Ra.apply(pe) + (pg[i] - Ra.apply(pe[0]))
    j = np.clip(np.searchsorted(tg, te), 0, len(tg) - 1)
    return np.interp(grid, te - te[0], np.linalg.norm(pe2 - pg[j], axis=1))
fig, ax = plt.subplots(1, 3, figsize=(7.16, 2.3), constrained_layout=True)
grid = np.linspace(0, 250, 251)
for a, n in zip(ax, (1, 4, 7)):
    for cfg, lab, c in [("Sequence_param_noTC", "TC off", "#d95f02"), ("Sequence_param_F_L0", "TC on", "#1f77b4")]:
        E = np.array([err_curve(n, cfg, k, grid) for k in range(1, 21)])
        lo, med, hi = np.percentile(E, [10, 50, 90], axis=0)
        a.fill_between(grid, lo, hi, color=c, alpha=0.25, lw=0); a.plot(grid, med, color=c, label=lab)
    a.set_title(f"Sequence {n}"); a.set_xlabel("time [s]")
ax[0].set_ylabel("position error [m]")
fig.legend(*ax[0].get_legend_handles_labels(), loc="outside upper center", ncol=2); save(fig, "fig_error_time")

# ---- Fig C: robustness to extrinsic error (dots: individual sequences, dash: mean over 7 sequences)
M = load(f"{DATA}/merged_off.csv")
CF = [("Sequence_param_F", "baseline (no ext. estimation)", "#555555"),
      ("Sequence_param_ext_wide_F_imp1orig", "original Jacobian", "#e7298a"),
      ("Sequence_param_ext_wide_F_imp1", "corrected Jacobian (imp. 1)", "#1b9e77"),
      ("Sequence_param_ext_mid_F_imp2", "gated, mid prior", "#7570b3")]
fig, ax = plt.subplots(1, 2, figsize=(7.16, 2.6), constrained_layout=True)
for a, (ki, t) in zip(ax, [(0, "APE translation [m]"), (2, "RPE translation, 10 m [m]")]):
    for j, (stem, lab, c) in enumerate(CF):
        for l, L in enumerate(("L0", "L3")):
            vals = np.array([np.mean(M[f"{stem}_{L}"][s], axis=0)[ki] for s in SEQS])
            xc = l + (j - 1.5) * 0.18
            a.plot(xc + np.linspace(-0.04, 0.04, 7), vals, "o", ms=2, color=c, alpha=0.55)
            a.plot([xc], [vals.mean()], "_", ms=10, mew=2, color=c, label=lab if l == 0 else None)
    a.set_xticks([0, 1]); a.set_xticklabels(["nominal extrinsics", "10 deg / 15 cm error"]); a.set_yscale("log"); a.set_title(t)
fig.legend(*ax[0].get_legend_handles_labels(), loc="outside upper center", ncol=4); save(fig, "fig_robust")

# ---- Fig D: extrinsic and time-offset convergence
conv = collections.defaultdict(dict)
pat = re.compile(r"^(\S+)\s+(L\d)\s+\(\d+, \d+\)\s+Sequence(\d)\s+(\S+)\s+(\S+)\s+(\S+)\s*$")
for line in open(f"{DATA}/final_converge.txt"):
    m = pat.match(line)
    if m: cfg, L, s, td, rot, tr = m.groups(); conv[(cfg, L)][int(s)] = (float(td), float(rot), float(tr))
SER = [("Sequence_param_ext_wide_F_imp1", "L0", "imp. 1, nominal", "#1b9e77", "o"), ("Sequence_param_ext_wide_F_imp1", "L3", "imp. 1, 10 deg / 15 cm", "#1b9e77", "s"),
       ("Sequence_param_ext_mid_F_imp2", "L0", "gated, nominal", "#7570b3", "o"), ("Sequence_param_ext_mid_F_imp2", "L3", "gated, 10 deg / 15 cm", "#7570b3", "s")]
fig, ax = plt.subplots(1, 3, figsize=(7.16, 2.5), constrained_layout=True)
for a, (idx, t) in zip(ax, [(1, "rotation error vs nominal [deg]"), (2, "translation error vs nominal [cm]"), (0, "estimated t_d [s]")]):
    for j, (cfg, L, lab, c, mk) in enumerate(SER):
        a.plot(np.arange(1, 8) + (j - 1.5) * 0.12, [conv[(cfg, L)][s][idx] for s in SEQS], mk, color=c, ms=3, ls="", label=lab)
    a.set_xticks(range(1, 8)); a.set_title(t); a.set_xlabel("sequence")
ax[0].axhline(10, color="k", ls=":", lw=0.8); ax[1].axhline(15, color="k", ls=":", lw=0.8)
ax[2].set_ylim(-0.125, -0.105); ax[2].axhline(-0.114, color="k", ls=":", lw=0.8)
fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncol=4); save(fig, "fig_converge")

# ---- Fig E: deterministic IRLS vs the RANSAC run distribution
I = load(f"{DATA}/irls_off.csv"); R = M["Sequence_param_F_L0"]
fig, ax = plt.subplots(1, 2, figsize=(7.16, 2.3))
for a, (ki, t) in zip(ax, [(0, "APE translation [m]"), (2, "RPE translation, 10 m [m]")]):
    a.boxplot([[r[ki] for r in R[s]] for s in SEQS], positions=list(SEQS), widths=0.5, showfliers=False, medianprops={"color": "k"})
    for stem, lab, mk in [("irls1s0", "Huber", "o"), ("irls1s1", "Huber+SNR", "s"), ("irls2s0", "Cauchy", "^"), ("irls2s1", "Cauchy+SNR", "D")]:
        a.plot(list(SEQS), [np.mean(I[f"Sequence_param_F_{stem}_L0"][s], axis=0)[ki] for s in SEQS], mk, ms=3, ls="", label=lab)
    a.set_title(t); a.set_xlabel("sequence (box: 100 RANSAC runs)")
ax[0].legend(ncol=2); save(fig, "fig_irls")
