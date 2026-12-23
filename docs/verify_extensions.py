"""Rebuild the interactive tables from published CSVs. Python 3, standard library."""

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

if not __debug__:
    raise SystemExit("Verification requires Python without -O.")
root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent


def load(key):
    with (root / (key + ".csv")).open() as f:
        yield from csv.DictReader(f)


base = {}
for src in ("branches", "stress", "alternative"):
    for a in load(src):
        key = tuple(
            map(
                int,
                (
                    a.get("rank", 1),
                    a["heading_deg"],
                    a["extra_mm"],
                    a.get("velocity_ff", a.get("controller")),
                ),
            )
        )
        assert key not in base
        base[key] = a
assert len(base) == 4875
table = {}
checks = 0
gains = {}
for family, n in [("gain", 7), ("delay", 5), ("pose", 8), ("clearance", 10)]:
    groups = defaultdict(dict)
    for a in load(family):
        r, h, e = map(int, (a["rank"], a["heading_deg"], a["extra_mm"]))
        g = float(a["gain"])
        k = {"gain": str(g), "delay": a["delay_ms"]}.get(
            family, f"{int(g)}|{a['dy_mm']}|{a['yaw_deg']}"
        )
        assert h in range(-24, 25, 2) and e in range(-12, 13, 2)
        assert (h, e) not in groups[r, k]
        for t in ["800", "1200"]:
            assert (int(a["pass_" + t]) == 1) == (
                float(a["mm_" + t]) <= 5
                and float(a["deg_" + t]) <= 5
                and not int(a["bad_" + t])
            )
        if (family == "gain" and g in (0, 1)) or (family == "delay" and k == "0"):
            b = base[r, h, e, int(g) if family == "gain" else 2]
            for old, new in [
                ("pass", "pass_800"),
                ("end_mm", "mm_800"),
                ("end_deg", "deg_800"),
                ("tip_mae_mm", "tip_mae_mm"),
            ]:
                assert abs(float(a[new]) - float(b[old])) < 0.000001, (a, b)
            checks += 1
        groups[r, k][h, e] = a
    assert len(groups) == 5 * n
    for (r, k), d in groups.items():
        assert len(d) == 325
        A = d.values()

        def count(t, rows=A):
            return sum(int(a["pass_" + str(t)]) for a in rows)

        metric = [
            count(800),
            count(1200),
            round(sum(float(a["tip_mae_mm"]) for a in A) / 325, 3),
            sum(a["pass_800"] != a["pass_1200"] for a in A),
            sum(int(a["trigger_ms"]) >= 0 for a in A),
        ]
        if family in ("pose", "clearance"):
            nominal = (
                gains[r, k[0] + ".0"] if family == "pose" else groups[r, k[0] + "|0|0"]
            )
            metric.extend(
                sum(
                    int(a["pass_" + str(t)]) * int(nominal[key]["pass_" + str(t)])
                    for key, a in d.items()
                )
                for t in (800, 1200)
            )
        if family in ("gain", "pose", "clearance"):
            metric.extend(
                "".join(d[key]["pass_" + str(t)] for key in sorted(d))
                for t in (800, 1200)
            )
        table.setdefault(family, {}).setdefault(r, {})[k] = metric
    if family == "gain":
        gains = groups
    print(f"{family:10} {len(groups) * 325:>6,} runs")
assert checks == 4875
output = Path(sys.argv[2]) if len(sys.argv) > 2 else root / "sweeps.js"
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text("window.SWEEPS=" + json.dumps(table, separators=(",", ":")) + ";\n")
print("Verified 48,750 rows and 4,875 baseline matches.")
