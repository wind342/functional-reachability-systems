from __future__ import annotations

import csv
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "figure_data" / "fig4_scale.csv"
OUTPUT = Path(__file__).resolve().parent / "fig4_scale_and_constraints.pdf"
OUTPUT_PNG = Path(__file__).resolve().parent / "fig4_scale_and_constraints.png"


def load_rows() -> list[dict[str, str]]:
    with DATA.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    rows = load_rows()
    names = [row["system"] for row in rows]
    parameters = [int(row["trainable_parameters"]) for row in rows]
    constraints = [int(row["distinct_constraints"]) for row in rows]
    seconds = [float(row["training_seconds"]) for row in rows]
    bpb = [float(row["best_bpb"]) for row in rows]
    top1 = [100 * float(row["top1_at_best_bpb"]) for row in rows]
    colors = ["#009E73", "#0072B2", "#D55E00"]
    markers = ["o", "s", "X"]

    mpl.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 7.2,
            "axes.titlesize": 8.0,
            "axes.labelsize": 7.2,
            "xtick.labelsize": 6.7,
            "ytick.labelsize": 6.7,
            "legend.fontsize": 6.7,
            "pdf.fonttype": 42,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )

    fig, axes = plt.subplots(1, 3, figsize=(7.15, 2.05), layout="constrained")

    ax = axes[0]
    for i, name in enumerate(names):
        ax.scatter(parameters[i], i, s=42, marker=markers[i], color=colors[i], zorder=3)
        label = f"{parameters[i] / 1e6:.2f}M" if i == 0 else (
            f"{parameters[i] / 1e6:.1f}M" if i == 1 else f"{parameters[i] / 1e9:.2f}B"
        )
        ax.annotate(label, (parameters[i], i), xytext=(5, 0), textcoords="offset points",
                    va="center", ha="left", fontsize=6.3)
    ax.set_xscale("log")
    ax.set_xlim(7e5, 4.5e9)
    ax.set_yticks(range(len(names)), ["FRS", "Dense", "Sparse"])
    ax.invert_yaxis()
    ax.set_xlabel("Trainable parameters (log scale)")
    ax.set_title("A  Parameter space", loc="left")
    ax.grid(axis="x", color="#D7DCE2", linewidth=0.7)

    ax = axes[1]
    for i, name in enumerate(names):
        ax.scatter(seconds[i], constraints[i], s=42, marker=markers[i], color=colors[i], label=name, zorder=3)
        label = f"{constraints[i] / 1e6:.3g}M"
        offset = (5, 2) if i < 2 else (-5, 2)
        ax.annotate(label, (seconds[i], constraints[i]), xytext=offset,
                    textcoords="offset points", ha="left" if i < 2 else "right",
                    va="bottom", fontsize=6.3)
    ax.set_yscale("log")
    ax.set_xlim(850, 1430)
    ax.set_ylim(7e3, 9e6)
    ax.set_xlabel("Registered training time (s)")
    ax.set_ylabel("Distinct constraints processed")
    ax.set_title("B  Constraint throughput", loc="left")
    ax.grid(color="#D7DCE2", linewidth=0.7)

    ax = axes[2]
    x = list(range(len(names)))
    for i in x:
        ax.scatter(i, bpb[i], s=48, marker=markers[i], color=colors[i], zorder=3)
        offset = (12, 6) if i == 0 else (0, 6)
        ax.annotate(f"{bpb[i]:.3f}\n{top1[i]:.1f}%", (i, bpb[i]),
                    xytext=offset, textcoords="offset points",
                    ha="left" if i == 0 else "center",
                    va="bottom", fontsize=6.2, linespacing=0.95)
    ax.set_ylim(3.20, 4.10)
    ax.set_ylabel("Best held-out BPB (lower is better)")
    ax.set_xticks(x, ["FRS", "Dense", "Sparse"])
    ax.set_title("C  Functional readout", loc="left")
    ax.grid(axis="y", color="#D7DCE2", linewidth=0.7)

    fig.savefig(OUTPUT, facecolor="white")
    fig.savefig(OUTPUT_PNG, dpi=300, facecolor="white")
    print(OUTPUT)
    print(OUTPUT_PNG)


if __name__ == "__main__":
    main()
