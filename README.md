# FEETECH STS3215 12 V BAM replay

A runnable reference for teams comparing actuator models with recorded position trajectories. Phynectra reproduces the contributor's reported replay using the original six fitted models and test logs.

## Run it

Use Python 3.12 and Git. Download and extract [the replay kit](feetech-sts3215-12v-bam-pr20.zip). From the extracted directory, with a virtual environment active, install the pinned BAM runtime. Download `feetech_sts3215_12V_raw.zip` from [the author's data release](https://github.com/T-K-233/bam/releases/tag/sts3215-12v-bam-data-v1), then run the replay. The script checks the raw archive's SHA-256 before processing it.

```sh
python -m pip install "git+https://github.com/T-K-233/bam.git@ca3b3a3bae9373017ff75e37f3e486cdb782049b"
python replay_sts3215_12v.py feetech_sts3215_12V_raw.zip
```

## Conditions and results

The 24 P=8 position-control trials come from one 12 V bench setup. The source reports firmware 3.10, device model 777, and an acceleration profile disabled. The commercial suffix is unconfirmed. The script uses BAM native simulation and the source's 5 ms preprocessing. Mean position MAE across trials for M1 through M6 was 20.78, 12.32, 12.04, 10.54, 10.25 and 10.48 mrad. See [the replay report](verification.json) for group results.

The original contributor used this trial group to select fitting restarts. Treat the report as reproducibility evidence under those conditions. Other voltages, firmware, loads and installed robot behavior need their own validation.

## Hardware references

The actuator manufacturer is Shenzhen FEETECH RC Model Co., Ltd. The 12 V [ST-3215-C018 manufacturer page](https://www.feetechrc.com/525603) and [RobotShop listing, RB-Fit-155](https://www.robotshop.com/products/feetech-12v-30kgcm-magnetic-encoding-servo-sts3215) document a retail model in the same family. The bench unit's commercial suffix and exact purchase source remain unconfirmed. Verify the SKU and revision before using retail specifications for a replay.

## Credits and data rights

T-K-233 contributed the six unmodified parameter files in [BAM PR #20](https://github.com/Rhoban/bam/pull/20). The pinned contribution is licensed under [Apache-2.0](LICENSE.txt) for the BAM material. See [NOTICE](NOTICE.txt) for file hashes and scope. The original experimental archive remains with its author. Phynectra provides the replay wrapper and derived report.

[Request another actuator model or operating condition](https://robotasset.qinhuanfireflyhk.chatgpt.site/en/request?intent=buy-model&entry=simulation&utm_source=github&lp=simulation&v=outcome&utm_campaign=round1_us_sg&utm_content=sts3215_12v_replay)

[Report a replay or integration result](https://github.com/phynectra/sts3215-12v-replay/issues). Include the fit and operating conditions you used.

## Contact

[Phynectra Robotics website](https://robotasset.qinhuanfireflyhk.chatgpt.site/en) · [contact@phynectra.com](mailto:contact@phynectra.com)
