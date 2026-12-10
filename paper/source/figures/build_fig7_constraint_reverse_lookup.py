from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from statistics import median



HERE = Path(__file__).resolve().parent
PAPER = HERE.parent
ROOT = HERE.parents[2]
DATA_DIR = PAPER / "figure_data"

SOURCES = {
    "Fixed-distance transport": ROOT / "output/frs_terminal_pfh_lookup_v1/formal/RESULT.json",
    "Complete-prefix mixing": ROOT / "output/frs_terminal_cumsum_pfh_v1/formal/RESULT.json",
    "Constraint-addressed lookup": ROOT / "output/frs_language_constraint_route_pfh_v2/formal/RESULT.json",
}

CSV_OUT = DATA_DIR / "fig7_constraint_reverse_lookup.csv"
PROVENANCE_OUT = DATA_DIR / "fig7_constraint_reverse_lookup_provenance.json"
PDF_OUT = HERE / "fig7_constraint_reverse_lookup.pdf"
PNG_OUT = HERE / "fig7_constraint_reverse_lookup.png"

BLUE = "#0072B2"
ORANGE = "#D55E00"
GREEN = "#009E73"
GRAY = "#6B7280"
LIGHT = "#F3F5F7"
DARK = "#172033"


def load(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def arm_median(result: dict, mode: str) -> float:
    return median(
        float(arm["exhaustive_test"]["bpb"])
        for arm in result["arms"]
        if arm["mode"] == mode
    )


def build_rows() -> list[dict[str, object]]:
    dyadic = load(SOURCES["Fixed-distance transport"])
    cumsum = load(SOURCES["Complete-prefix mixing"])
    routed = load(SOURCES["Constraint-addressed lookup"])

    rows = [
        {
            "operation": "Fixed-distance transport",
            "local_test_bpb": arm_median(dyadic, "local_pfh"),
            "historical_test_bpb": arm_median(dyadic, "dyadic_pfh"),
            "pass_count": int(
                dyadic["adjudication"]["seeds_passing_both_long_distance_directions"]
            ),
            "seed_count": 3,
            "added_parameters": 4608,
            "targets_per_arm": 10_240_000,
            "status": dyadic["adjudication"]["status"],
        },
        {
            "operation": "Complete-prefix mixing",
            "local_test_bpb": arm_median(cumsum, "local_cumsum"),
            "historical_test_bpb": arm_median(cumsum, "cumsum_pfh"),
            "pass_count": int(
                cumsum["adjudication"]["seeds_passing_both_long_distance_directions"]
            ),
            "seed_count": 3,
            "added_parameters": 6144,
            "targets_per_arm": 10_240_000,
            "status": cumsum["adjudication"]["status"],
        },
        {
            "operation": "Constraint-addressed lookup",
            "local_test_bpb": float(
                routed["medians"]["exhaustive_test"]["local"]["all"]["bpb"]
            ),
            "historical_test_bpb": float(
                routed["medians"]["exhaustive_test"]["routed"]["all"]["bpb"]
            ),
            "pass_count": sum(bool(v) for v in routed["seed_direction_passes"].values()),
            "seed_count": len(routed["seed_direction_passes"]),
            "added_parameters": int(routed["added_trainable_parameters"]),
            "targets_per_arm": 5_001_216,
            "status": routed["adjudication"],
        },
    ]
    for row in rows:
        row["delta_test_bpb"] = float(row["historical_test_bpb"]) - float(
            row["local_test_bpb"]
        )
    return rows


def write_evidence(rows: list[dict[str, object]]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    fields = [
        "operation",
        "local_test_bpb",
        "historical_test_bpb",
        "delta_test_bpb",
        "pass_count",
        "seed_count",
        "added_parameters",
        "targets_per_arm",
        "status",
    ]
    with CSV_OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    provenance = {
        "schema": "frs-constraint-reverse-lookup-figure-v1",
        "sources": {
            name: {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256(path)}
            for name, path in SOURCES.items()
        },
        "derived_csv": CSV_OUT.relative_to(ROOT).as_posix(),
        "transformation": (
            "Three-seed medians of exhaustive-test BPB are recomputed from each "
            "registered local and historical arm. Delta is historical minus matched local."
        ),
    }
    PROVENANCE_OUT.write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    rows = build_rows()
    write_evidence(rows)
    from draw_fig7_readable import render
    render(rows, PDF_OUT, PNG_OUT)
    print(PDF_OUT)
    print(PNG_OUT)
    print(CSV_OUT)
    print(PROVENANCE_OUT)


if __name__ == "__main__":
    main()
