from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from statistics import median

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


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


def box(ax, xy, width, height, text, edge=GRAY, face="white", fontsize=6.6):
    patch = FancyBboxPatch(
        xy,
        width,
        height,
        boxstyle="round,pad=0.018,rounding_size=0.025",
        linewidth=1.15,
        edgecolor=edge,
        facecolor=face,
    )
    ax.add_patch(patch)
    ax.text(
        xy[0] + width / 2,
        xy[1] + height / 2,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
        color=DARK,
        linespacing=1.05,
    )
    return patch


def arrow(ax, start, end, color=GRAY, style="-|>", lw=1.15):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle=style,
            mutation_scale=8,
            linewidth=lw,
            color=color,
            shrinkA=1.5,
            shrinkB=1.5,
        )
    )


def setup_diagram_axis(ax, title):
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title(title, loc="left", pad=4, fontweight="bold")


def draw_diagrams(axes):
    ax = axes[0]
    setup_diagram_axis(ax, "A  Fixed distance")
    box(ax, (0.04, 0.53), 0.26, 0.20, "current\nstate", edge=BLUE, face="#EAF4FB")
    box(ax, (0.37, 0.53), 0.26, 0.20, "fixed-lag\nstate", edge=GRAY, face=LIGHT)
    box(ax, (0.70, 0.53), 0.24, 0.20, "paired\npath", edge=ORANGE, face="#FFF3E8")
    arrow(ax, (0.30, 0.63), (0.37, 0.63))
    arrow(ax, (0.63, 0.63), (0.70, 0.63))
    ax.text(0.50, 0.36, "location retained;\nrelevance unknown", ha="center", va="center", fontsize=6.6)
    ax.text(0.50, 0.12, "1/3 registered seeds pass", ha="center", va="center", fontsize=6.8, color=ORANGE, fontweight="bold")

    ax = axes[1]
    setup_diagram_axis(ax, "B  Complete-prefix mix")
    for y in (0.70, 0.55, 0.40):
        box(ax, (0.03, y), 0.20, 0.12, "history", edge=GRAY, face=LIGHT, fontsize=6.2)
        arrow(ax, (0.23, y + 0.06), (0.43, 0.61))
    box(ax, (0.43, 0.49), 0.22, 0.22, "prefix\nmixture", edge=GRAY, face=LIGHT)
    box(ax, (0.72, 0.50), 0.23, 0.20, "paired\npath", edge=ORANGE, face="#FFF3E8")
    arrow(ax, (0.65, 0.60), (0.72, 0.60))
    ax.text(0.51, 0.30, "all states retained;\nrelation identity mixed", ha="center", va="center", fontsize=6.6)
    ax.text(0.51, 0.10, "0/3 registered seeds pass", ha="center", va="center", fontsize=6.8, color=ORANGE, fontweight="bold")

    ax = axes[2]
    setup_diagram_axis(ax, "C  Constraint-addressed lookup")
    box(ax, (0.02, 0.55), 0.22, 0.18, "current\ncondition", edge=BLUE, face="#EAF4FB")
    box(ax, (0.30, 0.55), 0.25, 0.18, "match prior\n$x_s=x_t$", edge=GREEN, face="#E9F7F2", fontsize=6.0)
    box(ax, (0.61, 0.55), 0.20, 0.18, "retrieve\n$h_{s+1}$", edge=GREEN, face="#E9F7F2")
    box(ax, (0.86, 0.55), 0.12, 0.18, "PH", edge=ORANGE, face="#FFF3E8")
    arrow(ax, (0.24, 0.64), (0.30, 0.64), color=GREEN)
    arrow(ax, (0.55, 0.64), (0.61, 0.64), color=GREEN)
    arrow(ax, (0.81, 0.64), (0.86, 0.64), color=GREEN)
    ax.text(0.50, 0.35, "condition $\\rightarrow$ relation $\\rightarrow$\nhistorical input $\\rightarrow$ readout", ha="center", va="center", fontsize=6.6)
    ax.text(0.50, 0.12, "3/3 registered seeds pass", ha="center", va="center", fontsize=6.8, color=GREEN, fontweight="bold")


def draw_effect(ax, rows):
    names = ["Fixed distance", "Complete-prefix mix", "Constraint-addressed"]
    deltas = [float(row["delta_test_bpb"]) for row in rows]
    colors = [BLUE, ORANGE, GREEN]
    markers = ["o", "X", "s"]
    y = [2, 1, 0]

    ax.axvline(0, color=DARK, linewidth=0.9, linestyle="--", zorder=1)
    for yi, delta, color, marker in zip(y, deltas, colors, markers):
        ax.hlines(yi, min(0, delta), max(0, delta), color=color, linewidth=2.1, zorder=2)
        ax.scatter(delta, yi, color=color, marker=marker, s=42, zorder=3)
        ha = "right" if delta < -0.01 else "left"
        xoff = -5 if ha == "right" else 5
        ax.annotate(
            f"{delta:+.4f} BPB",
            (delta, yi),
            xytext=(xoff, 0),
            textcoords="offset points",
            ha=ha,
            va="center",
            fontsize=6.7,
            fontweight="bold" if yi == 0 else "normal",
        )
    ax.set_yticks(y, names)
    ax.set_xlim(-0.050, 0.012)
    ax.set_ylim(-0.65, 2.65)
    ax.set_xlabel(r"Median exhaustive-test $\Delta$BPB: historical path $-$ matched local path (lower is better)")
    ax.set_title("D  Only addressed history improves the population readout", loc="left", fontweight="bold")
    ax.grid(axis="x", color="#D7DCE2", linewidth=0.7)


def main() -> None:
    rows = build_rows()
    write_evidence(rows)

    mpl.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 7.0,
            "axes.titlesize": 7.6,
            "axes.labelsize": 7.0,
            "xtick.labelsize": 6.6,
            "ytick.labelsize": 6.7,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )

    fig = plt.figure(figsize=(7.15, 3.75), layout="constrained")
    grid = fig.add_gridspec(2, 3, height_ratios=[1.35, 1.0])
    top_axes = [fig.add_subplot(grid[0, i]) for i in range(3)]
    effect_ax = fig.add_subplot(grid[1, :])
    draw_diagrams(top_axes)
    draw_effect(effect_ax, rows)

    fig.savefig(PDF_OUT, bbox_inches="tight", facecolor="white")
    fig.savefig(PNG_OUT, dpi=300, bbox_inches="tight", facecolor="white")
    print(PDF_OUT)
    print(PNG_OUT)
    print(CSV_OUT)
    print(PROVENANCE_OUT)


if __name__ == "__main__":
    main()
