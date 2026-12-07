# SYSC 5702 W, Project 4: Experimental Investigation of Radar-Inertial Sensor Fusion

Author: `Rami Mrad` (Carleton University, Fall 2026)

This repository is a fork of **EKF-RIO-TC** ("EKF-Based Radar-Inertial Odometry With Online
Temporal Calibration", IEEE Robotics and Automation Letters, 2025; arXiv 2502.00661). It contains

1. a **baseline reproduction** of the paper's results on its seven self-collected radar-inertial sequences,
2. **two extensions** evaluated against that baseline,
3. all scripts, parameter files, stored results and figures needed to reproduce the report.

Sensors: 4D/mmWave radar (TI AWR1843) + IMU, handheld platform, OptiTrack ground truth.
Use the `project4` branch.

| | What | Where |
|---|---|---|
| Baseline | EKF-RIO-TC, upstream code, default parameters | `Sequence_param` (temporal calibration on), `Sequence_param_noTC` (off) |
| Improvement 1 | Corrected extrinsic-rotation Jacobian, enabling joint spatiotemporal calibration | `JACMODE=1` with `Sequence_param_ext_wide` |
| Improvement 2 | Deterministic IRLS (Cauchy weights + SNR weighting) radar ego-velocity estimator, replacing RANSAC | `IRLS=2 SNRW=1` (code in `reve/`) |
| Ablations | Original Jacobian, excitation-gated estimation, NIS noise adaptation, rotation-only estimation, Doppler-scale sweep, lever-arm test | see "Experiment interface" |

## 1. Requirements

* Linux with **Docker** (tested with Docker 29 on Ubuntu 24.04). Everything else, including ROS Noetic
  (Ubuntu 20.04), is inside the image. ROS is *not* needed on the host.
* About 2 GB for the image. Quick reproduction needs little extra space; the full run writes roughly 1 MB per run.

## 2. Quick start (about 15-20 minutes)

```bash
git clone --recurse-submodules -b project4 https://github.com/ramimrad01/SYSC5702_Project4_EKF-RIO-TC.git ekf-rio-tc
cd ekf-rio-tc
docker build -t ekfrio:noetic docker/
mkdir -p data
docker run -it --rm \
  -v "$PWD":/ws/src/EKF-RIO-TC -v "$PWD/data":/data \
  -v ekfrio_build:/ws/build -v ekfrio_devel:/ws/devel -v ekfrio_logs:/ws/logs \
  ekfrio:noetic bash
# --- inside the container ---
/ws/src/EKF-RIO-TC/tools/reproduce.sh quick
```

If the repository was obtained as a zip, skip the clone: unzip, `cd` into the folder and continue with `docker build`.
`docker/run.sh` is only the author's convenience launcher (hard-coded paths); use the command above instead.

`reproduce.sh quick` does the following:

1. (nothing to patch: the IRLS option is part of the vendored `reve/` directory),
2. builds the catkin workspace,
3. copies the scripts to `/data` and extracts the ground truth from the bags (`/data/gt/SequenceN_gt.tum`),
4. runs 5 runs per stochastic configuration on all 7 sequences (baseline with and without temporal calibration,
   baseline and improvement 1 at 0 and at 10 deg / 15 cm extrinsic error) and one run of improvement 2 (deterministic),
5. evaluates with `evo` and prints the tables.

Outputs, on the host in `./data`:

* `reproduce_table_offset_corrected.txt`, `reproduce_table_raw.txt`: per sequence and configuration, mean ± std of
  APE translation [m], APE rotation [deg], RPE translation [m], RPE rotation [deg] (10 m segments). Rows for the
  baseline configurations show the paper's Table II value in brackets.
* `reproduce_summary_offset_corrected.txt`: averages over all 7 / tuned (1, 4, 7) / held-out (2, 3, 5, 6) sequences and
  the number of sequences improved against the baseline.
* `results_origin*.csv` (per-run metrics), `est/` (trajectories in TUM format, plus `.state` and `.nis` logs), `logs/`.

**Expected values (quick mode, offset-corrected summary, averages over 7 sequences; they vary slightly with the
random RANSAC runs):**

| Configuration | APE_t [m] | RPE_t [m] |
|---|---|---|
| Baseline, temporal calibration on (paper: 0.809 / 0.074) | about 0.81 | about 0.15 |
| Baseline, temporal calibration off (paper: 1.822 / 0.148) | about 1.85 | about 0.35 |
| Baseline with 10 deg / 15 cm extrinsic error | about 10.8 | about 1.09 |
| Improvement 1 with 10 deg / 15 cm extrinsic error | about 1.6 | about 0.21 |
| Improvement 1, nominal extrinsics | about 1.5 | about 0.21 |
| Improvement 2 (IRLS), nominal extrinsics | about 0.85 | about 0.15 |
| Improvements 1 + 2 combined, nominal extrinsics | about 1.28 | about 0.19 |
| Improvements 1 + 2 combined, 10 deg / 15 cm extrinsic error | about 1.35 | about 0.19 |

## 3. Full reproduction (about 5 hours)

```bash
# inside the container, as above
/ws/src/EKF-RIO-TC/tools/reproduce.sh full
```

100 runs per stochastic configuration on all 7 sequences, plus the two ablations (original Jacobian, gated estimation).
Run it detached if needed, e.g. start the container with `docker run -d ... bash -c "/ws/src/EKF-RIO-TC/tools/reproduce.sh full > /data/logs/full.out 2>&1"`
and keep the machine awake. The stored results of the original experiments are in `results/` (see section 7).

## 4. Experiment interface

All runs go through one script (inside the container, after building):

```bash
/data/run_batch.sh "<sequences>" <parameter-file-stem> <N> [first-run-index]
# example: 20 runs of improvement 1 on sequences 1 and 4 with a 10 deg / 15 cm extrinsic error
JACMODE=1 EXT=Sequence_extrinsic_L3 TAG=_demo /data/run_batch.sh "Sequence1 Sequence4" Sequence_param_ext_wide 20
```

The filter node is started directly on the bag (no roslaunch), about 2 s per run. Output:
`/data/est/<sequence>_<config><TAG>_<run>.tum` (+ `.tum.state` with t_d and the extrinsics, `.tum.nis` with the
innovation statistics) and `/data/logs/<...>.log`. Environment variables:

| Variable | Meaning (default) |
|---|---|
| `EXT` | extrinsic file stem in `config/sequence/` (`Sequence_extrinsic`; `Sequence_extrinsic_L0..L3` add 0/0, 3/5, 6/10, 10/15 deg/cm error) |
| `TAG` | suffix for the output file names |
| `JACMODE` | extrinsic-rotation Jacobian: 0 = original upstream (default), 1 = corrected (improvement 1), 2 = alternative tested in the study |
| `GATEW` | gyro-rate gate [rad/s] for extrinsic updates (0 = always on) |
| `NISADAPT` | 1 = NIS-based adaptive radar noise (ablation, default 0) |
| `IRLS` | ego-velocity estimator: 0 = RANSAC (default), 1 = Huber IRLS, 2 = Cauchy IRLS |
| `SNRW` | 1 = weight points by radar SNR in the IRLS estimator |

Parameter files (`ekf_rio_tc/config/sequence/`): `Sequence_param` (baseline, temporal calibration on),
`Sequence_param_noTC` (off), `Sequence_param_ext` (extrinsic estimation, tight prior), `Sequence_param_ext_wide`
(prior 0.10 m / 5 deg, used for improvement 1), `Sequence_param_ext_mid` (0.05 m / 2.5 deg, gated ablation),
`Sequence_param_ext_rot5`, `Sequence_param_ext_rot25` (rotation-only ablations), `Sequence_param_dv*` (Doppler-scale sweep).

Naming of the result sets (as used in `results/` and the scripts): `_F_L0`, `_F_L3` baseline at nominal and at 10 deg / 15 cm
extrinsic error; `_F_imp1_L*` improvement 1; `_F_imp1orig_L*` original-Jacobian ablation; `_F_imp2_L*` the excitation-gated
estimation ablation (historical tag name); `_F_irls<1|2>s<0|1>_L0` IRLS variants (Huber/Cauchy, without/with SNR weighting;
**improvement 2 is `_F_irls2s1_L0`**). `_F_imp12_L*` is improvement 1 and improvement 2 combined (`JACMODE=1 IRLS=2 SNRW=1`, deterministic).

The original launch-file interface also works (`roslaunch ekf_rio_tc Sequence_rosbag.launch sequence:=Sequence1 config:=Sequence_param tag:=1`);
it writes `/data/est/<sequence>_<config>_<tag>.tum`.

## 5. Evaluation

```bash
python3 /data/evaluate2.py origin <max-runs>                                   # raw
ROFF="1.59,0.76,-0.42" python3 /data/evaluate2.py origin <max-runs>            # with motion-capture frame offset removed
FILT="_F_imp1" python3 /data/evaluate2.py origin 100                           # restrict to file names matching a regex
python3 /data/summ_final.py /data/results_origin_off.csv                       # grouped summary
```

Metrics are computed with `evo` 1.31: trajectories associated within 0.02 s, **start-anchored alignment**
(`origin`; `umeyama` = best-fit alignment is also available), RMSE of APE translation and rotation, RPE over 10 m
segments. `ROFF` is a constant body-frame rotation (rotation vector in degrees) between the OptiTrack rigid-body frame and the
filter frame, estimated by `tools/rot_diag.py` from Sequence 1; it explains most of the rotation discrepancy to the paper and is a
diagnostic estimated from the filter's own output, not a calibration. The raw and the corrected numbers are both stored.
`tools/ext_converge.py` summarizes extrinsic and time-offset convergence, `tools/make_figures.py` produces the report figures.

## 6. Code changes relative to upstream

* `ekf_rio_tc/src/ekf_rio_ros.cpp`: export of the estimated trajectory (TUM format) and of t_d / extrinsics (`export_path` parameter).
* `ekf_rio_tc/launch/Sequence/Sequence_rosbag.launch`: `required="true"` (exit when the node finishes), `export_path` and `tag` arguments.
* `ekf_rio_tc/src/ekf_rio_filter.cpp`: NIS logging; extrinsic-rotation Jacobian modes (`ext_rot_jac_mode`; mode 1 is
  skew(v_R), consistent with the right-multiplicative error-state correction used in `getCorrectedQuaternion`); gyro-rate gate (`ext_gate_w`);
  optional NIS-based noise adaptation (`nis_adapt`). All switches default to the original behaviour.
* `reve/` (REVE by Christopher Doer, vendored from `spearwin/reve` at commit `20e1f62d7423d6e408fb56a1fa51a763b8a02382`; it is no longer a git submodule): adds the deterministic IRLS ego-velocity estimator (`irls_mode`, `snr_weight`). `tools/reve_irls.patch` is the exact diff against that upstream commit, kept for reference.
* New: `docker/`, `tools/`, `results/`, parameter and extrinsic files listed above.

## 7. Stored results and figures

* `results/baseline/`: 100-run baseline results (raw and offset-corrected) and `environment.txt` (commit hashes, library versions).
* `results/final/`: final evaluation (7 sequences x 100 runs x baseline / improvement 1 / ablations, nominal and perturbed extrinsics).
* `results/improvements/`: sweeps and ablations (extrinsic study, gate sweep, rotation-only test, IRLS variants, Doppler-scale sweep).
* `results/figures/`: figures as PDF and PNG (`make_figures.py`).

Raw trajectories (about 1 GB) are not stored; `reproduce.sh full` regenerates them.

## 8. Scripts in `tools/`

`reproduce.sh` (entry point), `verify_clean_clone.sh` (host-side test: fresh clone, image build, quick reproduction),
`run_batch.sh`, `run_trials.sh` (batch runners), `extract_gt.py`, `evaluate2.py`, `summ_final.py`, `ext_converge.py`,
`rot_diag.py`, `lever_diag.py`, `irls_report.py`, `make_figures.py`, `reve_irls.patch`, and the scripts used for the individual
sweeps (`run_final.sh`, `run_irls.sh`, `run_gate_sweep.sh`, `run_jac_test.sh`, `run_rot_test.sh`, `extras.sh`, `overnight.sh`, `make_loo_ext.py`, `run_ext_study.sh`, `make_ext_variants.py`), plus smaller helpers (`irls_timing.sh`, `imu_rates.py`, `nis_summary3.py`, `summ3.py`, `evaluate.py` = earlier version of `evaluate2.py`, `bagparams.yaml`).

## 9. Known limitations

* The paper's results on ICINS2021 and ColoRadar were **not** reproduced (the launch and parameter files are from upstream; the datasets were not downloaded).
* The runs use ROS Noetic in Docker; a native build on Ubuntu 24.04 is not supported.
* The numpy 1.17.4 / scipy 1.10.1 version warning inside the container is harmless (the filter is C++; the metrics were cross-checked with OpenVINS' `ov_eval`).

## 10. Attribution and license

Based on EKF-RIO-TC (GPL-3.0) and REVE (Radar Ego Velocity Estimator, Christopher Doer, KIT, GPL-3.0). This repository stays under GPL-3.0.
The original README is kept as `README_upstream.md`. The seven bags (`ekf_rio_tc/datasets/`) are the upstream authors' data.
