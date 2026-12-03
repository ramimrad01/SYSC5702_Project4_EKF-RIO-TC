import csv, collections, numpy as np, sys
path = sys.argv[1]
d = collections.defaultdict(lambda: collections.defaultdict(list))
for r in csv.DictReader(open(path)):
    if r["seq"] in ("Sequence1", "Sequence4", "Sequence7"):
        d[r["config"]][r["seq"]].append([float(r[k]) for k in ("APE_t", "APE_r", "RPE_t", "RPE_r")])
print(f"{'config':48s} nseq  APE_t  APE_r  RPE_t  RPE_r   (mean over Seq 1,4,7)")
for c, s in sorted(d.items()):
    m = np.mean([np.mean(v, axis=0) for v in s.values()], axis=0)
    print(f"{c:48s} {len(s):4d} {m[0]:6.2f} {m[1]:6.2f} {m[2]:6.3f} {m[3]:6.3f}")
