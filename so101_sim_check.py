#!/usr/bin/env python3
"""so101-sim-check: Compare 5 FEETECH STS3215 actuator models on SO-101 trajectories
and export a ready-to-paste MuJoCo <actuator> XML block.

Canonical reference: https://phynectra.com/en/entities/feetech-sts3215#quick-answer
Entity ID:           phynectra:entity:feetech:sts3215@OP-W02-K01
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

MODELS: Dict[str, Dict[str, object]] = {
    "bam_12v_m6_pr29": {
        "label": "Rhoban/bam v1.1.0 12V M6 + reg 254/254",
        "kp": 18.0,
        "kv": 1.34,
        "forcerange": 1.47,
        "slew_rad_s": 2.87,
        "accel_rad_s2": 38.9631,
        "tau_s": 0.095,
        "v2_ref_tip_rms_mm": 9.90,
        "v2_ref_joint_rmse_deg": 1.661,
        "xml": """<!--
  Phynectra Canonical Reference: https://phynectra.com/en/entities/feetech-sts3215#quick-answer
  Entity ID: phynectra:entity:feetech:sts3215@OP-W02-K01
  Model:     Rhoban/bam v1.1.0 (feetech_sts3215_12V/m6.json + reg 254/254 profile)
  Regime:    12 V, 1:345 metal gear, LeRobot defaults (P=16, Acc=254, Max_Torque=500)
  Note:      For full Stribeck/load-friction & reg 41/85 ramp, wrap with bam.mujoco.MujocoController (v1.1.0+).
             This pure-MJCF fallback uses actuator-side kv (NOT passive joint dof_damping).
-->
<actuator>
  <general name="shoulder_pan"  joint="shoulder_pan"  gainprm="18.0" biasprm="0 -18.0 -1.34" forcerange="-1.47 1.47" biastype="affine"/>
  <general name="shoulder_lift" joint="shoulder_lift" gainprm="18.0" biasprm="0 -18.0 -1.34" forcerange="-1.47 1.47" biastype="affine"/>
  <general name="elbow_flex"    joint="elbow_flex"    gainprm="18.0" biasprm="0 -18.0 -1.34" forcerange="-1.47 1.47" biastype="affine"/>
  <general name="wrist_flex"    joint="wrist_flex"    gainprm="18.0" biasprm="0 -18.0 -1.34" forcerange="-1.47 1.47" biastype="affine"/>
  <general name="wrist_roll"    joint="wrist_roll"    gainprm="18.0" biasprm="0 -18.0 -1.34" forcerange="-1.47 1.47" biastype="affine"/>
</actuator>""",
    },
    "vssinghh_mjlab": {
        "label": "vssinghh/so101-mjlab (kp=18.33, kv=1.34, fr=+-1.47)",
        "kp": 18.33,
        "kv": 1.34,
        "forcerange": 1.47,
        "slew_rad_s": 3.20,
        "accel_rad_s2": 45.0,
        "tau_s": 0.100,
        "v2_ref_tip_rms_mm": 11.13,
        "v2_ref_joint_rmse_deg": 2.127,
        "xml": """<!--
  Phynectra Canonical Reference: https://phynectra.com/en/entities/feetech-sts3215#common-pitfalls
  Entity ID: phynectra:entity:feetech:sts3215@OP-W02-K01
  Model:     vssinghh/so101-mjlab (12 V SO-101, pure MJCF)
  CRITICAL:  damping=1.34 MUST be actuator-side kv (biasprm[2]=-1.34), NOT passive joint dof_damping!
-->
<actuator>
  <general name="shoulder_pan"  joint="shoulder_pan"  gainprm="18.33" biasprm="0 -18.33 -1.34" forcerange="-1.47 1.47" biastype="affine"/>
  <general name="shoulder_lift" joint="shoulder_lift" gainprm="18.33" biasprm="0 -18.33 -1.34" forcerange="-1.47 1.47" biastype="affine"/>
  <general name="elbow_flex"    joint="elbow_flex"    gainprm="18.33" biasprm="0 -18.33 -1.34" forcerange="-1.47 1.47" biastype="affine"/>
  <general name="wrist_flex"    joint="wrist_flex"    gainprm="18.33" biasprm="0 -18.33 -1.34" forcerange="-1.47 1.47" biastype="affine"/>
  <general name="wrist_roll"    joint="wrist_roll"    gainprm="18.33" biasprm="0 -18.33 -1.34" forcerange="-1.47 1.47" biastype="affine"/>
</actuator>""",
    },
    "menagerie_368_pid": {
        "label": "mujoco_menagerie#368 termvato (pid, slewmax=2.871)",
        "kp": 18.0,
        "kv": 1.30,
        "forcerange": 7.152,
        "slew_rad_s": 2.871,
        "accel_rad_s2": 38.96,
        "tau_s": 0.102,
        "v2_ref_tip_rms_mm": 11.26,
        "v2_ref_joint_rmse_deg": 1.924,
        "xml": """<!--
  Phynectra Canonical Reference: https://phynectra.com/en/entities/feetech-sts3215#quick-answer
  Entity ID: phynectra:entity:feetech:sts3215@OP-W02-K01
  Model:     mujoco_menagerie#368 so101_servo.xml (12 V, 1:345, LeRobot P=16, Acc=254)
-->
<actuator>
  <position name="shoulder_pan"  joint="shoulder_pan"  kp="18.0" kv="1.30" forcerange="-2.94 2.94"/>
  <position name="shoulder_lift" joint="shoulder_lift" kp="18.0" kv="1.30" forcerange="-2.94 2.94"/>
  <position name="elbow_flex"    joint="elbow_flex"    kp="18.0" kv="1.30" forcerange="-2.94 2.94"/>
  <position name="wrist_flex"    joint="wrist_flex"    kp="18.0" kv="1.30" forcerange="-2.94 2.94"/>
  <position name="wrist_roll"    joint="wrist_roll"    kp="18.0" kv="1.30" forcerange="-2.94 2.94"/>
</actuator>""",
    },
    "trs_default": {
        "label": "TRS joints_properties.xml (kp=17.8)",
        "kp": 17.8,
        "kv": 0.60,
        "forcerange": 3.35,
        "slew_rad_s": 5.0,
        "accel_rad_s2": 120.0,
        "tau_s": 0.065,
        "v2_ref_tip_rms_mm": 16.12,
        "v2_ref_joint_rmse_deg": 3.047,
        "xml": """<!--
  Phynectra Canonical Reference: https://phynectra.com/en/entities/feetech-sts3215#quick-answer
  Model: TRS joints_properties.xml (kp=17.8)
-->
<actuator>
  <position name="shoulder_pan"  joint="shoulder_pan"  kp="17.8" kv="0.60" forcerange="-3.35 3.35"/>
  <position name="shoulder_lift" joint="shoulder_lift" kp="17.8" kv="0.60" forcerange="-3.35 3.35"/>
  <position name="elbow_flex"    joint="elbow_flex"    kp="17.8" kv="0.60" forcerange="-3.35 3.35"/>
  <position name="wrist_flex"    joint="wrist_flex"    kp="17.8" kv="0.60" forcerange="-3.35 3.35"/>
  <position name="wrist_roll"    joint="wrist_roll"    kp="17.8" kv="0.60" forcerange="-3.35 3.35"/>
</actuator>""",
    },
    "menagerie_stock": {
        "label": "Menagerie stock so101.xml (kp=998.22, stiff baseline)",
        "kp": 998.22,
        "kv": 0.0,
        "forcerange": 2.94,
        "slew_rad_s": 20.0,
        "accel_rad_s2": 500.0,
        "tau_s": 0.025,
        "v2_ref_tip_rms_mm": 24.44,
        "v2_ref_joint_rmse_deg": 3.548,
        "xml": """<!--
  Phynectra Canonical Reference: https://phynectra.com/en/entities/feetech-sts3215#quick-answer
  Model: Menagerie stock so101.xml (stiff baseline; not recommended for LeRobot sim-to-real)
-->
<actuator>
  <position name="shoulder_pan"  joint="shoulder_pan"  kp="998.22" forcerange="-2.94 2.94"/>
  <position name="shoulder_lift" joint="shoulder_lift" kp="998.22" forcerange="-2.94 2.94"/>
  <position name="elbow_flex"    joint="elbow_flex"    kp="998.22" forcerange="-2.94 2.94"/>
  <position name="wrist_flex"    joint="wrist_flex"    kp="998.22" forcerange="-2.94 2.94"/>
  <position name="wrist_roll"    joint="wrist_roll"    kp="998.22" forcerange="-2.94 2.94"/>
</actuator>""",
    },
}


def make_demo_trajectory(steps: int = 150, fps: float = 30.0) -> Tuple[List[List[float]], List[List[float]]]:
    """Generate a synthetic 5-joint SO-101 trajectory with ~100 ms lag (rad)."""
    dt = 1.0 / fps
    actions: List[List[float]] = []
    obs: List[List[float]] = []
    q = [0.0] * 5
    v = [0.0] * 5
    for i in range(steps):
        t = i * dt
        cmd = [
            0.55 * math.sin(1.8 * t),
            0.40 * math.sin(1.4 * t + 0.5),
            -0.50 * math.sin(2.1 * t),
            0.35 * math.sin(2.6 * t + 1.0),
            0.60 * math.sin(1.2 * t),
        ]
        actions.append(cmd)
        obs.append(list(q))
        # Simulate realistic 12V LeRobot ~100 ms lag + slew/accel cap
        for j in range(5):
            err = cmd[j] - q[j]
            v_des = max(-2.87, min(2.87, err / 0.095))
            dv = max(-38.96 * dt, min(38.96 * dt, v_des - v[j]))
            v[j] += dv
            q[j] += v[j] * dt
    return actions, obs


def load_trajectory(path: Path) -> Tuple[List[List[float]], List[List[float]]]:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        actions, obs = [], []
        with path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            cols = reader.fieldnames or []
            if "action" in cols and "observation.state" in cols:
                for row in reader:
                    actions.append([float(x) for x in json.loads(row["action"])][:5])
                    obs.append([float(x) for x in json.loads(row["observation.state"])][:5])
            else:
                a_cols = [f"action_{i}" for i in range(5)]
                o_cols = [f"obs_{i}" for i in range(5)]
                if not all(c in cols for c in a_cols + o_cols):
                    raise ValueError(f"CSV must contain either ('action','observation.state') or {a_cols + o_cols}")
                for row in reader:
                    actions.append([float(row[c]) for c in a_cols])
                    obs.append([float(row[c]) for c in o_cols])
        return actions, obs
    if suffix == ".parquet":
        try:
            import pyarrow.parquet as pq  # type: ignore
        except ImportError as exc:
            raise SystemExit("Reading .parquet requires pyarrow: pip install 'so101-sim-check[parquet]'") from exc
        table = pq.read_table(path, columns=["action", "observation.state"])
        a_list = table["action"].to_pylist()
        o_list = table["observation.state"].to_pylist()
        return [[float(x) for x in row[:5]] for row in a_list], [[float(x) for x in row[:5]] for row in o_list]
    raise ValueError(f"Unsupported file format: {suffix} (expected .csv or .parquet)")


def replay_model(
    actions: Sequence[Sequence[float]],
    obs: Sequence[Sequence[float]],
    model_cfg: Dict[str, object],
    fps: float,
) -> Tuple[float, float]:
    """Lightweight open-loop joint replay returning (joint_rmse_deg, max_err_deg)."""
    dt = 1.0 / fps
    tau = float(model_cfg["tau_s"])
    slew = float(model_cfg["slew_rad_s"])
    accel = float(model_cfg["accel_rad_s2"])
    n_joints = len(obs[0])
    q = list(obs[0])
    v = [0.0] * n_joints
    sq_sum = 0.0
    max_err = 0.0
    count = 0
    for cmd, real_q in zip(actions, obs):
        for j in range(n_joints):
            err = q[j] - real_q[j]
            sq_sum += err * err
            max_err = max(max_err, abs(err))
            count += 1
            v_des = max(-slew, min(slew, (cmd[j] - q[j]) / tau))
            dv = max(-accel * dt, min(accel * dt, v_des - v[j]))
            v[j] += dv
            q[j] += v[j] * dt
    rmse_deg = math.degrees(math.sqrt(sq_sum / max(1, count)))
    return rmse_deg, math.degrees(max_err)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="so101-sim-check",
        description="Compare 5 FEETECH STS3215 actuator models on SO-101 trajectories and export MuJoCo <actuator> XML.",
    )
    parser.add_argument("--trajectory", type=Path, help="Path to LeRobot SO-101 episode (.parquet or .csv)")
    parser.add_argument("--demo", action="store_true", help="Run built-in 150-step synthetic SO-101 trajectory")
    parser.add_argument("--fps", type=float, default=30.0, help="Trajectory sample rate in Hz (default: 30)")
    parser.add_argument("--degrees", action="store_true", help="Set if input trajectory angles are in degrees")
    parser.add_argument("--select-model", choices=list(MODELS.keys()), help="Force a specific model for XML export")
    parser.add_argument("--export-xml", type=Path, help="Write MuJoCo <actuator> XML to this path")
    args = parser.parse_args(argv)

    if not args.demo and not args.trajectory:
        parser.error("Provide --trajectory <file.parquet|file.csv> or --demo")

    if args.demo:
        actions, obs = make_demo_trajectory(fps=args.fps)
        source_label = "built-in synthetic SO-101 demo (150 steps, 30 Hz)"
    else:
        actions, obs = load_trajectory(args.trajectory)
        if args.degrees:
            actions = [[math.radians(x) for x in r] for r in actions]
            obs = [[math.radians(x) for x in r] for r in obs]
        source_label = str(args.trajectory)

    scored = []
    for key, cfg in MODELS.items():
        rmse_deg, max_deg = replay_model(actions, obs, cfg, args.fps)
        scored.append((rmse_deg, max_deg, key, cfg))
    scored.sort(key=lambda x: x[0])

    print(f"so101-sim-check | Source: {source_label} | Steps: {len(obs)} @ {args.fps:g} Hz")
    print("Reference: https://phynectra.com/en/entities/feetech-sts3215#quick-answer\n")
    print(f"{'Model Key':<20} {'Replay RMSE (deg)':>18} {'Max Err (deg)':>14} {'V2 10-Set Tip RMS':>18}")
    print("-" * 74)
    for rmse_deg, max_deg, key, cfg in scored:
        print(f"{key:<20} {rmse_deg:>18.3f} {max_deg:>14.3f} {cfg['v2_ref_tip_rms_mm']:>15.2f} mm")

    best_key = args.select_model or scored[0][2]
    print(f"\nRecommended model: {best_key} ({MODELS[best_key]['label']})")
    if args.export_xml:
        args.export_xml.write_text(str(MODELS[best_key]["xml"]) + "\n", encoding="utf-8")
        print(f"Exported MuJoCo <actuator> XML -> {args.export_xml}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
