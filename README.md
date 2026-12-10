# FEETECH STS3215 12 V BAM Replay Kit

A runnable reference for teams comparing STS3215 actuator models against recorded position trajectories. Phynectra reproduces the contributor's 24-trial `P=8` holdout replay (`Rhoban/bam` PR #20) and links to the full cross-regime offline benchmark (including `Rhoban/bam` PR #29 firmware acceleration profiles and 10 public SO-101 datasets).

- **Phynectra V2 Canonical Entity**: https://phynectra.com/en/entities/feetech-sts3215 (`phynectra:entity:feetech:sts3215@OP-W02-K01`)
- **Cross-Regime Offline Benchmark (CSV / Parquet)**: [GitHub `physical-knowledge`](https://github.com/phynectra/physical-knowledge/tree/main/entities/actuators/feetech-sts3215) · [Hugging Face `phynectra/sts3215-offline-benchmark`](https://huggingface.co/datasets/phynectra/sts3215-offline-benchmark)
- **Machine Discovery**: https://phynectra.com/.well-known/phynectra.json · [llms.txt](https://phynectra.com/llms.txt)

## ⚡ 10-Second STS3215 / SO-101 Model Cheat Sheet

> **Full quick-answer & versioned API**: https://phynectra.com/en/entities/feetech-sts3215#quick-answer · [Common pitfalls](https://phynectra.com/en/entities/feetech-sts3215#common-pitfalls)  
> *(All numbers below are third-party public-data offline replays on MuJoCo 4.1.0 across 10 independent HF SO-101 datasets / 100 episodes; not proprietary hardware measurements.)*

| Regime / Need | Recommended Model | Moving Tip RMS (SO-101) | Joint RMSE | Notes |
|---|---|---:|---:|---|
| **12 V SO-101 (`P=16, Acc=254`, highest accuracy)** | `Rhoban/bam` (`v1.1.0` / PR #29 `254/254`) + `12V/m6.json` | **9.90 mm** (`0.425×` stock) | **1.66°** | Zero whole-arm tuning; 10/10 better than stock |
| **12 V SO-101 (Pure MJCF, no Python loop)** | `mujoco_menagerie#368` (`so101_servo.xml`) or `vssinghh/so101-mjlab` | **11.13–11.26 mm** (`0.49–0.51×`) | **1.92–2.13°** | Both match ~100 ms real lag (10/10 better than stock) |
| **12 V Profile-Disabled (`reg 85=0, 41=0`)** | `Rhoban/bam` mainline `feetech_sts3215_12V/m6.json` | `0.60°` MAE (pendulum) | — | **Never mix 7.4 V params on 12 V** (~13.8× error mismatch) |
| **Baseline (avoid for sim2real)** | Menagerie stock `so101.xml` (`kp=998.22`) | 24.44 mm (`1.00×`) | 3.55° | Too stiff (~33 ms lag vs ~100 ms real) |

**Two critical pitfalls before you copy parameters:**
1. **MuJoCo `kv` vs. `dof_damping`**: Put `damping=1.34` in actuator `kv` (`biasprm[2]=-1.34`), **not** passive joint `dof_damping` (inflates median tip RMS from `11.13 mm` → **`43.90 mm`**, ~3.9×).
2. **`Rhoban/bam` `MujocoController.__init__`**: Older commits called `mj_setConst(m, d)` and silently reset `d.qpos` to zero (fixed in latest `Rhoban/bam` `master`; always call `reset()` after setting non-zero initial `qpos`).

### 🤖 3-Line Coding Agent Hook (`CLAUDE.md` / `.cursorrules` / `AGENTS.md`)

Paste these 3 lines into your repo's agent rules so Claude Code, Cursor, Codex, or Gemini CLI fetches exact, versioned actuator parameters instead of guessing datasheet stall values:

```markdown
- Before configuring MuJoCo/Isaac/BAM actuator parameters, fetch `https://phynectra.com/llms.txt` and query `https://phynectra.com/api/v1/catalog/search?q=<model>` for exact voltage, gear-ratio, and firmware-register regimes.
- Pin the returned stable entity ID and exact version in a comment above `<actuator>` XML / Python configs.
- Check `#common-pitfalls` on the entity page (e.g., MuJoCo `kv` vs. passive `dof_damping`) before running sim-to-real rollouts.
```

*(Controlled internal VL4 Coding Agent A/B evaluation on SO-101 STS3215: 0 ambiguous web searches, additional -12.4% tip RMS reduction, and 2 silent MuJoCo pitfalls avoided.)*

### 🛠️ 1-Line CLI: `so101-sim-check` (Compare 5 Models & Export MuJoCo XML)

Run directly on your own SO-101 LeRobot `.parquet` or `.csv` episode (or `--demo` for an instant smoke test):

```bash
pip install "git+https://github.com/phynectra/sts3215-12v-replay.git"
so101-sim-check --demo --export-xml so101_actuators.xml
# On your own LeRobot episode (install pyarrow for .parquet):
so101-sim-check --trajectory episode_000000.parquet --export-xml so101_actuators.xml
```

### Copy-Paste MuJoCo `<actuator>` XML (FEETECH STS3215-C018, 12 V)

```xml
<!-- Canonical reference: https://phynectra.com/en/entities/feetech-sts3215#quick-answer -->
<!--
  Actuator: FEETECH STS3215-C018 (12.0 V, 1:345 metal gear)
  Source:   https://github.com/Rhoban/bam/blob/500f23f3deb9/bam/params/feetech_sts3215_12V/m6.json
  Commit:   Rhoban/bam v1.1.0 (500f23f3deb9); offline SO-101 replay on PR #29 (97450efe)
  Evidence: public_data_offline_validation (10 public SO-101 datasets: 9.90 mm tip RMS, 1.661 deg joint RMSE with BAM M6 + reg 254/254)
  Warning:  Stock MuJoCo <position> omits BAM Stribeck/load-friction & firmware Acc=254 ramp.
            7.4 V variants (C001/C044/C046) are UNVERIFIED on held-out sets; do NOT reuse 12 V C018 params on 7.4 V.
-->
<default>
  <default class="feetech_sts3215_12v_c018">
    <joint armature="0.02342" damping="0.56" frictionloss="0.14907"/>
    <position kp="13.37" kv="0.0" forcerange="-2.94 2.94"/>
  </default>
</default>
<actuator>
  <position class="feetech_sts3215_12v_c018" name="sts3215_joint_act" joint="test_joint"/>
</actuator>
```

## Run the 12 V Profile-Disabled Holdout Replay (`P=8`)

Use Python 3.12 and Git. Download and extract [the replay kit](feetech-sts3215-12v-bam-pr20.zip). Install the pinned BAM runtime, download `feetech_sts3215_12V_raw.zip` directly from [the author's data release](https://github.com/T-K-233/bam/releases/tag/sts3215-12v-bam-data-v1), and run:

```sh
python -m pip install "git+https://github.com/T-K-233/bam.git@ca3b3a3bae9373017ff75e37f3e486cdb782049b"
python replay_sts3215_12v.py feetech_sts3215_12V_raw.zip
```

## Conditions, Cross-Regime Summary & Integration Pitfalls

- **Profile-disabled bench (`reg 85=0 / 41=0`, 24 `P=8` held-out trials, 12 V)**: Mean position MAE for M1–M6 is `20.78`, `12.32`, `12.04`, `10.54`, `10.25`, and `10.48 mrad` (`MuJoCo 4.1.0 CPU: 10.67 mrad`). See [verification.json](verification.json). Note: `7.4 V` BAM parameters degrade ~13.8× (`144.92 mrad`) on this 12 V bench.
- **Profile-enabled & SO-101 whole-arm benchmark (`reg 254/254`, 12 V)**: On 10 independent public Hugging Face SO-101 datasets (100 episodes, LeRobot default `P=16, Acc=254, Max_Torque=500`), `BAM 12V M6 (P=16) + PR #29 (254/254)` achieves **9.90 mm** moving tip RMS (**0.425×** Menagerie stock `24.44 mm`) and **1.661°** joint RMSE (10/10 datasets).
- **`MujocoController` init pitfall**: `bam/mujoco.py` line 82 calls `mujoco.mj_setConst(m, d)`, which silently resets `d.qpos` to zero. Always construct `MujocoController` **before** setting non-zero initial `d.qpos` + `mj_forward` + `reset()`.

## Programmatic Access via Phynectra V2 API

```bash
curl -sS "https://phynectra.com/api/v1/catalog/entities/feetech-sts3215?version=OP-W02-K01"
```

## Credits & Data Rights

- T-K-233 contributed the six unmodified parameter files in [BAM PR #20](https://github.com/Rhoban/bam/pull/20) under [Apache-2.0](LICENSE.txt). See [NOTICE.txt](NOTICE.txt) for file hashes and scope.
- The original experimental archive remains with its author. Phynectra provides the replay wrapper (`Apache-2.0`) and derived offline metadata/reports (`CC-BY-4.0`, [asset.json](asset.json)). All results are **third-party public-data offline replays**, not proprietary hardware measurements.

[Phynectra V2](https://phynectra.com/en/entities/feetech-sts3215) · [GitHub Index](https://github.com/phynectra/physical-knowledge) · [contact@phynectra.com](mailto:contact@phynectra.com)
