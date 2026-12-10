from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt


FILE = Path(__file__).resolve()
PAPER = FILE.parents[1]
ROOT = FILE.parents[3]
RESULT_PATH = ROOT / "output/frs_100m_constraint_stress_v1/registered/RESULT.json"
VALIDATION_PATH = (
    ROOT / "output/frs_100m_constraint_stress_v1/registered/VALIDATION_REPORT.json"
)
TRACE_CSV = PAPER / "figure_data/fig5_100m_trace.csv"
REPLAY_CSV = PAPER / "figure_data/fig5_100m_replays.csv"
OUTPUT_PDF = FILE.parent / "fig5_100m_constraint_residence.pdf"
OUTPUT_PNG = FILE.parent / "fig5_100m_constraint_residence.png"


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_source_tables(result: dict, validation: dict) -> None:
    trace_fields = [
        "attempted_constraints",
        "accepted_constraints",
        "learning_rate",
        "brakes_used",
        "wiki_bpb",
        "wiki_top1",
        "wiki_mean_margin",
        "wiki_median_margin",
        "ag_bpb",
        "ag_top1",
    ]
    rows = [
        {
            "attempted_constraints": 0,
            "accepted_constraints": 0,
            "learning_rate": result["initial"]["learning_rate"],
            "brakes_used": 0,
            "wiki_bpb": result["initial"]["wiki"]["bpb"],
            "wiki_top1": result["initial"]["wiki"]["top1"],
            "wiki_mean_margin": result["initial"]["wiki"]["mean_margin"],
            "wiki_median_margin": result["initial"]["wiki"]["median_margin"],
            "ag_bpb": result["initial"]["ag_news"]["bpb"],
            "ag_top1": result["initial"]["ag_news"]["top1"],
        }
    ]
    for item in result["trace"]:
        rows.append(
            {
                "attempted_constraints": item["attempted_constraints"],
                "accepted_constraints": item["accepted_constraints"],
                "learning_rate": item["learning_rate"],
                "brakes_used": item["brakes_used"],
                "wiki_bpb": item["wiki"]["bpb"],
                "wiki_top1": item["wiki"]["top1"],
                "wiki_mean_margin": item["wiki"]["mean_margin"],
                "wiki_median_margin": item["wiki"]["median_margin"],
                "ag_bpb": item["ag_news"]["bpb"],
                "ag_top1": item["ag_news"]["top1"],
            }
        )
    with TRACE_CSV.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=trace_fields)
        writer.writeheader()
        writer.writerows(rows)

    replay_fields = [
        "brake_index",
        "restored_accepted_constraints",
        "matched_accepted_constraints",
        "old_learning_rate",
        "new_learning_rate",
        "old_wiki_bpb",
        "new_wiki_bpb",
        "delta_new_minus_old",
        "improved",
        "consecutive_trigger_verified",
    ]
    with REPLAY_CSV.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=replay_fields)
        writer.writeheader()
        writer.writerows(validation["matched_replay_pairs"])


def main() -> None:
    result = load_json(RESULT_PATH)
    validation = load_json(VALIDATION_PATH)
    write_source_tables(result, validation)

    rows = [{**result["initial"], "attempted_constraints": 0}]
    rows.extend(result["trace"])
    x = [row["attempted_constraints"] / 1e6 for row in rows]
    wiki_bpb = [row["wiki"]["bpb"] for row in rows]
    wiki_margin = [row["wiki"]["median_margin"] for row in rows]
    wiki_top1 = [100 * row["wiki"]["top1"] for row in rows]
    ag_top1 = [100 * row["ag_news"]["top1"] for row in rows]
    brake_x = [
        event["attempted_constraints"] / 1e6
        for event in result["events"]
        if event["event"] == "RESTORE_AND_BRAKE"
    ]
    replays = validation["matched_replay_pairs"]

    blue = "#0072B2"
    green = "#009E73"
    orange = "#D55E00"
    gray = "#5B6573"
    grid = "#D7DCE2"

    mpl.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 8.2,
            "axes.titlesize": 9.1,
            "axes.labelsize": 8.3,
            "xtick.labelsize": 7.5,
            "ytick.labelsize": 7.5,
            "legend.fontsize": 7.2,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )

    fig, axes = plt.subplots(2, 2, figsize=(7.15, 4.35), layout="constrained")

    ax = axes[0, 0]
    ax.plot(x, wiki_bpb, color=blue, linewidth=1.45, marker="o", markersize=2.3)
    for position in brake_x:
        ax.axvline(position, color=orange, linewidth=0.55, alpha=0.25)
    ax.scatter([120], [result["best"]["wiki"]["bpb"]], marker="*", s=54,
               color=orange, edgecolor="white", linewidth=0.5, zorder=5)
    ax.text(118.5, 2.48, "best 2.3438", color=orange, ha="right", fontsize=7.2)
    ax.set_ylabel("WikiText held-out BPB")
    ax.set_title("A  Constraint absorption")
    ax.grid(axis="y", color=grid, linewidth=0.65)

    ax = axes[0, 1]
    ax.axhline(0, color="#202733", linewidth=0.9, linestyle="--")
    ax.plot(x, wiki_margin, color=green, linewidth=1.45, marker="s", markersize=2.3)
    for position in brake_x:
        ax.axvline(position, color=orange, linewidth=0.55, alpha=0.25)
    positive = next(
        (row for row in rows if row["wiki"]["median_margin"] > 0), None
    )
    if positive is not None:
        px = positive["attempted_constraints"] / 1e6
        py = positive["wiki"]["median_margin"]
        ax.scatter([px], [py], s=38, marker="D", color=green, edgecolor="white",
                   linewidth=0.5, zorder=5)
        ax.annotate("median margin > 0", (px, py), xytext=(px - 3, py + 0.22),
                    ha="right", fontsize=7.1,
                    arrowprops={"arrowstyle": "-", "color": green, "lw": 0.7})
    ax.set_ylabel("WikiText median margin")
    ax.set_title("B  Population capability boundary")
    ax.grid(axis="y", color=grid, linewidth=0.65)

    ax = axes[1, 0]
    ax.plot(x, wiki_top1, color=blue, linewidth=1.45, label="WikiText",
            marker="o", markersize=2.3)
    ax.plot(x, ag_top1, color=green, linewidth=1.35, linestyle="--",
            label="AG News", marker="s", markersize=2.2)
    ax.set_xlabel("Attempted constraints (millions)")
    ax.set_ylabel("Held-out top-1 (%)")
    ax.set_title("C  New- and old-domain decisions")
    ax.legend(frameon=False, loc="lower right")
    ax.grid(axis="y", color=grid, linewidth=0.65)

    ax = axes[1, 1]
    indices = [item["brake_index"] for item in replays]
    delta = [item["delta_new_minus_old"] for item in replays]
    colors = [green if value < 0 else orange for value in delta]
    markers = ["o" if item["consecutive_trigger_verified"] else "s" for item in replays]
    ax.axhline(0, color="#202733", linewidth=0.9, linestyle="--")
    for i, value, color, marker in zip(indices, delta, colors, markers):
        face = "white" if marker == "s" else color
        ax.scatter(i, value, marker=marker, s=42, facecolor=face,
                   edgecolor=color, linewidth=1.2, zorder=3)
    ax.text(4, delta[3] - 0.008, "disclosed\ntrigger deviation", color=gray,
            ha="center", va="top", fontsize=6.8)
    ax.text(7.92, -0.006, r"$\Delta$BPB +0.00013", color=orange,
            ha="right", va="top", fontsize=6.8)
    ax.set_xticks(indices)
    ax.set_xlabel("Restore-and-halve event")
    ax.set_ylabel(r"Matched replay $\Delta$BPB")
    ax.set_title("D  Same-state residence intervention")
    ax.grid(axis="y", color=grid, linewidth=0.65)

    for ax in axes.flat:
        if ax is not axes[1, 1]:
            ax.set_xlim(0, 123)
            ax.set_xticks([0, 25, 50, 75, 100, 122])

    fig.savefig(OUTPUT_PDF, facecolor="white")
    fig.savefig(OUTPUT_PNG, facecolor="white", dpi=220)
    print(OUTPUT_PDF)
    print(OUTPUT_PNG)


if __name__ == "__main__":
    main()
