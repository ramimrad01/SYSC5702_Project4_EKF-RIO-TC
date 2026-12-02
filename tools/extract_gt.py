#!/usr/bin/env python3
import rosbag
for n in range(1, 8):
    bag = f"/ws/src/EKF-RIO-TC/ekf_rio_tc/datasets/Sequence{n}.bag"
    out = f"/data/gt/Sequence{n}_gt.tum"
    cnt = 0
    with rosbag.Bag(bag) as b, open(out, "w") as f:
        for _, m, _ in b.read_messages(topics=["/mavros/vision_pose/pose"]):
            p, q = m.pose.position, m.pose.orientation
            f.write(f"{m.header.stamp.to_sec():.6f} {p.x} {p.y} {p.z} {q.x} {q.y} {q.z} {q.w}\n")
            cnt += 1
    print(out, cnt, "poses")
