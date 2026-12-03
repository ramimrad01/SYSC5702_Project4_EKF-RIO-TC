import sys, rosbag, numpy as np
P = float(sys.argv[1]) if len(sys.argv) > 1 else None
vals = []
for n in (1, 4, 7):
    w = []
    with rosbag.Bag(f"/ws/src/EKF-RIO-TC/ekf_rio_tc/datasets/Sequence{n}.bag") as b:
        for _, m, _ in b.read_messages(topics=["/imu/data"]):
            a = m.angular_velocity; w.append(np.sqrt(a.x**2 + a.y**2 + a.z**2))
    w = np.array(w)
    if P is None:
        print(f"Sequence{n}: |w| rad/s  p25 {np.percentile(w,25):.2f}  p50 {np.percentile(w,50):.2f}  p75 {np.percentile(w,75):.2f}  p90 {np.percentile(w,90):.2f}")
    else:
        vals.append(np.percentile(w, P))
if P is not None: print(f"{np.mean(vals):.2f}")
