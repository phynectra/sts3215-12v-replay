"""Replay the original contributor's 12 V STS3215 P=8 holdout with BAM PR #20."""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np

from bam.logs import Logs
from bam.model import load_model
from bam.simulate import Simulator


ARCHIVE_SHA256 = "435ddbcbb91d98009b7cc06f41b0f87f5fef2b9aa2fffb853d2cd660744876a3"


def replay(archive, parameters):
    if sha256(archive.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("Source archive SHA-256 differs from the reviewed release")
    with TemporaryDirectory() as temp, ZipFile(archive) as source:
        raw, processed = Path(temp)/"raw", Path(temp)/"processed"
        raw.mkdir()
        processed.mkdir()
        count = 0
        for name in source.namelist():
            if not name.endswith(".json"):
                continue
            data = source.read(name)
            log = json.loads(data)
            if log["kp"] != 8:
                continue
            destination = raw/Path(name).name
            if destination.exists() or (log["motor"], log["vin"]) != ("sts3215_12v", 12):
                raise ValueError(f"Unexpected holdout identity: {name}")
            destination.write_bytes(data)
            count += 1
        if count != 24:
            raise ValueError("Expected 24 original P=8 trials")
        subprocess.run([sys.executable, "-m", "bam.process", "--raw", str(raw), "--logdir",
                        str(processed), "--dt", "0.005"], check=True, stdout=sys.stderr)
        logs = Logs(str(processed)).logs
        if len(logs) != count:
            raise ValueError("The BAM preprocessing step changed the number of trials")
        report = []
        for fit in range(1, 7):
            key = f"m{fit}"
            model = load_model(str(parameters/f"{key}.json"))
            errors = defaultdict(list)
            for log in logs:
                predicted = np.asarray(Simulator(model).rollout_log(log, simulate_control=True)[0])
                observed = np.asarray([entry["position"] for entry in log["entries"]])
                if predicted.shape != observed.shape or not np.isfinite(predicted).all():
                    raise ValueError(f"Invalid rollout for {key}")
                errors[log["trajectory"]].append(float(np.mean(np.abs(predicted - observed)) * 1000))
            report.append({"fit": key, "mae_mrad": round(float(np.mean(sum(errors.values(), []))), 5),
                           "per_trajectory_mrad": {name: round(float(np.mean(values)), 5)
                                                   for name, values in sorted(errors.items())}})
        return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="original author ZIP")
    parser.add_argument("--parameters", type=Path, default=Path(__file__).resolve().parent/"parameters")
    args = parser.parse_args()
    print(json.dumps(replay(args.archive, args.parameters), indent=2))
