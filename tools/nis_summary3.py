#!/usr/bin/env python3
import glob, re, collections, numpy as np
agg = collections.defaultdict(list)
for f in glob.glob("/data/est/*.tum.nis"):
    try: d = np.loadtxt(f); e = np.loadtxt(f[:-4])
    except Exception: continue
    if d.ndim < 2 or e.ndim < 2 or len(d) < 10: continue
    t, p = e[:, 0], e[:, 1:4]
    k = np.searchsorted(t, t + 0.5).clip(max=len(t) - 1); dt = t[k] - t
    sp = np.where(dt > 0.25, np.linalg.norm(p[k] - p, axis=1) / np.maximum(dt, 1e-3), 0.0)
    mv = np.interp(d[:, 0], t, sp) > 0.3
    if mv.sum() < 10: continue
    has = d.shape[1] > 7
    g0 = d[mv, 1]; g1 = d[mv, 7] if has else g0; sc = d[mv, 6] if has else np.ones(mv.sum())
    key = re.sub(r"_\d+\.tum\.nis$", "", f.split("/")[-1])
    agg[key].append((np.median(g0), np.median(g1), g1.mean(), sc.mean()))
print("ideal (3 dof): median 2.37, mean 3.00")
print(f"{'run set':36s} median(nominal R)  median(after)  mean(after)  mean R-scale")
for k, v in sorted(agg.items()):
    a = np.array(v).mean(0); print(f"{k:36s} {a[0]:15.2f} {a[1]:14.2f} {a[2]:12.2f} {a[3]:12.2f}")
