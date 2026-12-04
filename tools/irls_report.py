import csv, collections, numpy as np
rows = collections.defaultdict(lambda: collections.defaultdict(list))
for f in ("/data/merged_off.csv", "/data/irls_off.csv"):
    for r in csv.DictReader(open(f)):
        c = r["config"]
        if c == "Sequence_param_F_L0" or "_F_irls" in c:
            rows[c][int(r["seq"][-1])].append([float(r[k]) for k in ("APE_t", "APE_r", "RPE_t", "RPE_r")])
base = rows["Sequence_param_F_L0"]
bm = {s: np.mean(v, axis=0) for s, v in base.items()}
bs = {s: np.std(v, axis=0) for s, v in base.items()}
G = {"all 7": range(1, 8), "tuned 1,4,7": (1, 4, 7), "held-out 2,3,5,6": (2, 3, 5, 6)}
print("run-to-run std, mean over sequences:               APE_t   RPE_t")
for c in sorted(rows):
    print(f"  {c:40s} {np.mean([np.std(v, axis=0)[0] for v in rows[c].values()]):.4f}  {np.mean([np.std(v, axis=0)[2] for v in rows[c].values()]):.4f}")
print("\nconfig                                 sequences         APE_t  APE_r  RPE_t  RPE_r   change vs RANSAC mean")
for c in sorted(rows):
    if c == "Sequence_param_F_L0": continue
    for g, idx in G.items():
        m = np.mean([np.mean(rows[c][s], axis=0) for s in idx], axis=0)
        b = np.mean([bm[s] for s in idx], axis=0)
        d = 100 * (m - b) / b
        print(f"{c:38s} {g:17s} {m[0]:6.2f} {m[1]:6.2f} {m[2]:6.3f} {m[3]:6.3f}   {d[0]:+4.0f}% {d[1]:+4.0f}% {d[2]:+4.0f}% {d[3]:+4.0f}%")
print("\nAPE_t z-score vs the 100 RANSAC runs (negative = better than the RANSAC mean):")
for c in sorted(rows):
    if c == "Sequence_param_F_L0": continue
    print(f"  {c:34s}", " ".join(f"S{s}:{(np.mean(rows[c][s], axis=0)[0] - bm[s][0]) / bs[s][0]:+5.1f}" for s in range(1, 8)))
