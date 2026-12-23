"""Check the public CSVs, or compare newly simulated outputs to those CSVs."""

import argparse
import csv
import json
import math
import subprocess
import sys
from hashlib import sha256
from itertools import zip_longest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "docs"
RESULT = ROOT / "results"
PRIMARY = {
    "calibration": 1001,
    "branches": 650,
    "stress": 3250,
    "spread": 325,
    "halfstep": 975,
    "alternative": 975,
}
EXTRA = {"gain": 11375, "delay": 8125, "pose": 13000, "clearance": 16250}
COUNTS = {
    1: [32, 26, 27],
    2: [25, 16, 16],
    6: [28, 28, 43],
    8: [29, 30, 47],
    12: [31, 27, 38],
}
CONTINUOUS = {
    "mu",
    "radius",
    "probe",
    "xy_train",
    "angle_train",
    "loss",
    "xy_tail",
    "angle_tail",
    "end_mm",
    "end_deg",
    "tip_mae_mm",
    "tip_max_mm",
    "depth_mm",
    "yaw_range_deg",
    "diameter_mm",
    "mm_800",
    "mm_1200",
    "deg_800",
    "deg_1200",
}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def compare(folder, name, size):
    """Compare the same ordered grid. Counts, labels, IDs and categorical fields are exact."""
    path = folder / (name + ".csv")
    with path.open(newline="") as left, (REF / path.name).open(newline="") as right:
        rows, ref = csv.reader(left), csv.reader(right)
        head = next(ref)
        require(next(rows) == head, f"{name}: header mismatch")
        count = 0
        for count, (actual, expected) in enumerate(zip_longest(rows, ref), 1):
            require(
                actual and expected and len(actual) == len(expected) == len(head),
                f"{name}: malformed row {count}",
            )
            for key, value, target in zip(head, actual, expected):
                if key in CONTINUOUS:
                    ok = math.isclose(
                        float(value), float(target), abs_tol=1e-5, rel_tol=0
                    )
                else:
                    ok = value == target
                if not ok:
                    raise SystemExit(
                        f"{name}, data row {count}, {key}: {value} vs reference {target}"
                    )
        require(count == size, f"{name}: expected {size} rows, found {count}")
        print(f"{name:14} {count:>6,} rows OK")


def headline(folder):
    counts = {k: [0] * 3 for k in COUNTS}
    totals = [0.0, 0.0]
    for name in ("branches", "stress", "alternative"):
        with (folder / (name + ".csv")).open() as f:
            for row in csv.DictReader(f):
                rank = int(row.get("rank", 1))
                mode = int(row.get("controller", row.get("velocity_ff")))
                passed = int(row["pass"])
                bad = int(row.get("forbidden_steps", row.get("forbidden_contacts")))
                require(
                    passed
                    == int(
                        float(row["end_mm"]) <= 5
                        and float(row["end_deg"]) <= 5
                        and not bad
                    ),
                    f"{name}: invalid pose decision",
                )
                counts[rank][mode] += passed
                if rank == 1 and mode < 2:
                    totals[mode] += float(row["tip_mae_mm"])
    require(counts == COUNTS, f"Unexpected fit counts {counts}")
    means = [round(s / 325, 2) for s in totals]
    require(means == [5.95, 0.23], f"Unexpected tool errors {means}")
    print("Fit 1 | position, feedforward, stop:", counts[1], "of 325")
    print("Mean probe errors (mm):", means)


def check_paper(folder):
    """Compare the typeset model-selection values with freshly evaluated fits."""

    def rows(name):
        with (folder / (name + ".csv")).open() as f:
            return list(csv.DictReader(f))

    def check_fields(row, keys, targets):
        for key, target in zip(keys, targets):
            require(
                abs(float(row[key]) - target) < 0.00051,
                f"Paper mismatch for {key}: {row[key]} vs {target}",
            )

    baseline = {row["method"]: row for row in rows("baselines")}
    for name, values in {
        "nominal": (1.358, 3.455, 16.199),
        "xy_only": (0.452, 2.691, 7.980),
        "joint": (0.539, 2.336, 1.142),
    }.items():
        check_fields(baseline[name], ("train_mm", "tail_mm", "tail_deg"), values)

    fits = rows("forcefit")
    require(len(fits) == 1001, "Missing force fits")
    for objective, values in (
        (lambda r: float(r["pose_loss"]), (2.575, 1.845, 2.093, 1.454)),
        (lambda r: float(r["combined_loss"]), (2.575, 1.845, 2.093, 1.454)),
        (
            lambda r: float(r["pose_loss"]) + 2 * float(r["train_force"]),
            (1.916, 4.640, 4.020, 1.006),
        ),
        (lambda r: float(r["train_force"]), (7.638, 23.418, 2.885, 1.317)),
    ):
        check_fields(
            min(fits, key=objective),
            ("tail_xy", "tail_deg", "mean_force", "tail_force"),
            values,
        )
    window = rows("wrench")[230:471]
    means = [
        round(sum(float(r[k]) for r in window) / 241, 2)
        for k in ("measured_xy_N", "modeled_xy_N")
    ]
    require(means == [4.07, 2.06], f"Mean force mismatch: {means}")
    print("Paper model selection and force means OK")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["published", "primary", "full"])
    mode = parser.parse_args().mode
    folder = REF if mode == "published" else RESULT
    sizes = PRIMARY if mode == "primary" else PRIMARY | EXTRA
    for entry in (ROOT / "scripts/expected.sha256").read_text().splitlines():
        expected, name = entry.split()
        file = REF / name
        require(
            sha256(file.read_bytes()).hexdigest() == expected,
            f"Released reference changed: {name}",
        )
    print("Reference checksums OK")
    if mode != "published":
        for name, size in sizes.items():
            compare(folder, name, size)
    if mode != "published":
        check_paper(folder)
    headline(folder)
    if mode != "primary":
        output = (
            ROOT / "build/verified.js" if mode == "published" else RESULT / "sweeps.js"
        )
        subprocess.run(
            [sys.executable, REF / "verify_extensions.py", folder, output], check=True
        )

        def read(path):
            return json.loads(path.read_text().split("=", 1)[1].strip().rstrip(";"))

        require(
            read(output) == read(REF / "sweeps.js"),
            "Regenerated sweep tables differ from the website.",
        )
        print(
            "All sweep counts, rounded means and paired action maps match the website."
        )


if __name__ == "__main__":
    main()
