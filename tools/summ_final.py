#!/usr/bin/env python3
import csv, collections, numpy as np, sys, re
d = collections.defaultdict(lambda: collections.defaultdict(list))
for r in csv.DictReader(open(sys.argv[1])):
    d[r["config"]][int(r["seq"][-1])].append([float(r[k]) for k in ("APE_t", "APE_r", "RPE_t", "RPE_r")])
G = {"all 7": range(1, 8), "tuned 1,4,7": (1, 4, 7), "held-out 2,3,5,6": (2, 3, 5, 6)}
mean = lambda c, i: np.mean(d[c][i], axis=0)
print(f"{'config':40s}{'sequences':18s}APE_t  APE_r  RPE_t  RPE_r")
for c in sorted(d):
    for g, idx in G.items():
        have = [i for i in idx if i in d[c]]
        if not have: continue
        m = np.mean([mean(c, i) for i in have], axis=0)
        print(f"{c:40s}{g:18s}{m[0]:6.2f} {m[1]:6.2f} {m[2]:6.3f} {m[3]:6.3f}")
print("\nsequences (of 7) improved vs baseline with the same extrinsic error:   APE_t APE_r RPE_t RPE_r")
for c in sorted(d):
    m = re.search(r"_(L\d)$", c); base = f"Sequence_param_F_{m.group(1)}" if m else ("Sequence_param_F_L0" if c.endswith("_F_loo") else None)
    if not base or c == base or base not in d: continue
    w = np.sum([mean(c, i) < mean(base, i) for i in range(1, 8) if i in d[c] and i in d[base]], axis=0)
    print(f"{c:46s} {w[0]:3d}    {w[1]:3d}    {w[2]:3d}    {w[3]:3d}")
