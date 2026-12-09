# FEETECH STS3215 12 V BAM Replay Kit

A runnable reference for teams comparing STS3215 actuator models against recorded position trajectories. Phynectra reproduces the contributor's 24-trial `P=8` holdout replay (`Rhoban/bam` PR #20) and links to the full cross-regime offline benchmark (including `Rhoban/bam` PR #29 firmware acceleration profiles and 10 public SO-101 datasets).

- **Phynectra V2 Canonical Entity**: https://phynectra.com/en/entities/feetech-sts3215 (`phynectra:entity:feetech:sts3215@OP-W02-K01`)
- **Cross-Regime Offline Benchmark (CSV / Parquet)**: [GitHub `physical-knowledge`](https://github.com/phynectra/physical-knowledge/tree/main/entities/actuators/feetech-sts3215) · [Hugging Face `phynectra/sts3215-offline-benchmark`](https://huggingface.co/datasets/phynectra/sts3215-offline-benchmark)
- **Machine Discovery**: https://phynectra.com/.well-known/phynectra.json · [llms.txt](https://phynectra.com/llms.txt)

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
