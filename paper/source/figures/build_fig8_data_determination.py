from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np


HERE = Path(__file__).resolve().parent
PAPER = HERE.parent
ROOT = HERE.parents[2]
DATA_OUT = PAPER / "figure_data"


def load(relative: str) -> dict:
    path = ROOT / relative
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def joint_trace(relative: str) -> tuple[list[int], list[int]]:
    result = load(relative)
    return (
        [int(row["update"]) for row in result["trace"]],
        [int(row["generation_readout"]["joint_successes"]) for row in result["trace"]],
    )


v13 = load("output/reach_tinystories_counterfactual_coordinate_v13/SUMMARY.json")
v14 = load("output/reach_tinystories_normal_exam_v14/SUMMARY.json")

switch_rows = [
    (
        "Redundant pool",
        600,
        100.0 * v13["groups"]["redundant_coord0"]["median_paired_instruction_switch_success"],
        3,
    ),
    (
        "Counterfactual pool",
        600,
        100.0 * v13["groups"]["counterfactual_coord0"]["median_paired_instruction_switch_success"],
        3,
    ),
    (
        "Counterfactual continued",
        3000,
        100.0 * float(np.median(v14["instruction_switch_success_all_seeds"])),
        3,
    ),
]

stage_sources = [
    (
        "Scale only",
        "output/reach_tinystories_constraint_scaling_v23/formal_seed_101/RESULT.json",
        "terminal",
    ),
    (
        "Separate anchors",
        "output/reach_tinystories_equalized_constraints_v24/formal_seed_101/RESULT.json",
        "terminal",
    ),
    (
        "Nonlinear weights",
        "output/reach_tinystories_difficulty_weighted_constraints_v25/formal_seed_101/RESULT.json",
        "terminal",
    ),
    (
        "Text repetition",
        "output/reach_tinystories_balanced_constraint_density_v26/formal_seed_101/RESULT.json",
        "terminal",
    ),
    (
        "Minimal bridges",
        "output/reach_tinystories_minimal_function_bridges_v27/formal_seed_101/RESULT.json",
        "peak",
    ),
]

stage_rows: list[tuple[str, int, str]] = []
for label, source, selector in stage_sources:
    result = load(source)
    if selector == "peak":
        value = max(int(row["generation_readout"]["joint_successes"]) for row in result["trace"])
    else:
        value = int(result["terminal"]["generation_readout"]["joint_successes"])
    stage_rows.append((label, value, source))

compact_path = "output/reach_tinystories_matched_width_v33/compact_w56/seed_101/RESULT.json"
wide_path = "output/reach_tinystories_matched_width_v33/wide_w192/seed_101/RESULT.json"
pretrained_path = "output/reach_tinystories_pretrained_relearn_v34/pretrained_w192/seed_101/RESULT.json"
compact = load(compact_path)
wide = load(wide_path)
pretrained = load(pretrained_path)
stage_rows.extend(
    [
        ("Factorial, compact", int(compact["selected_best"]["generation_readout"]["joint_successes"]), compact_path),
        ("Factorial, wide", int(wide["selected_best"]["generation_readout"]["joint_successes"]), wide_path),
    ]
)

DATA_OUT.mkdir(parents=True, exist_ok=True)
with (DATA_OUT / "fig8_instruction_switch.csv").open("w", newline="", encoding="utf-8") as handle:
    writer = csv.writer(handle)
    writer.writerow(["condition", "updates", "median_switch_success_percent", "seeds"])
    writer.writerows(switch_rows)

with (DATA_OUT / "fig8_constraint_ladder.csv").open("w", newline="", encoding="utf-8") as handle:
    writer = csv.writer(handle)
    writer.writerow(["stage", "joint_successes_of_64", "source"])
    writer.writerows(stage_rows)

with (DATA_OUT / "fig8_full_factorial_trajectories.csv").open("w", newline="", encoding="utf-8") as handle:
    writer = csv.writer(handle)
    writer.writerow(["initialization", "update", "joint_successes_of_64", "source"])
    for name, source in [("Random compact", compact_path), ("Random wide", wide_path), ("Pretrained wide", pretrained_path)]:
        updates, values = joint_trace(source)
        for update, value in zip(updates, values):
            writer.writerow([name, update, value, source])


mpl.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 8.0,
        "axes.titlesize": 9.0,
        "axes.labelsize": 8.2,
        "xtick.labelsize": 7.3,
        "ytick.labelsize": 7.3,
        "legend.fontsize": 7.0,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    }
)

blue = "#0072B2"
orange = "#D55E00"
green = "#009E73"
purple = "#7A5195"
grey = "#7A7A7A"

fig, axes = plt.subplots(
    1,
    3,
    figsize=(7.05, 2.75),
    layout="constrained",
    gridspec_kw={"width_ratios": [0.92, 1.20, 1.28]},
)

# Panel A: same diagnostic, so the common percentage axis is legitimate.
ax = axes[0]
x = np.arange(len(switch_rows))
vals = [row[2] for row in switch_rows]
colors = [grey, blue, green]
bars = ax.barh(x, vals, color=colors, edgecolor="black", linewidth=0.5)
ax.set_xlim(0, 108)
ax.set_xlabel("Instruction-switch success (%)")
ax.set_yticks(x, ["Redundant\n600 updates", "Counterfactual\n600 updates", "Counterfactual\n3,000 updates"])
ax.invert_yaxis()
ax.set_title("Input necessity", loc="left", fontweight="bold")
ax.text(-0.18, 1.07, "A", transform=ax.transAxes, fontweight="bold", fontsize=10)
ax.grid(axis="x", color="#D6DCE5", linewidth=0.6)
for bar, value in zip(bars, vals):
    ax.text(value + 2.5, bar.get_y() + bar.get_height() / 2, f"{value:.1f}", ha="left", va="center", fontweight="bold")

# Panel B: each point is a distinct intervention, not a connected trajectory.
ax = axes[1]
labels = [row[0] for row in stage_rows]
values = [row[1] for row in stage_rows]
y = np.arange(len(labels))
point_colors = [grey, blue, blue, orange, purple, green, green]
markers = ["o", "s", "s", "X", "D", "^", "^"]
for yi, value, color, marker in zip(y, values, point_colors, markers):
    ax.hlines(yi, 0, value, color="#CED4DD", linewidth=1.1)
    ax.scatter(value, yi, s=34, color=color, edgecolor="black", linewidth=0.4, marker=marker, zorder=3)
    ax.text(value + 1.5, yi, f"{value}", va="center", ha="left", fontweight="bold")
ax.set_xlim(0, 70)
ax.set_xlabel("Complete joint readouts (of 64)")
ax.set_yticks(y, labels)
ax.invert_yaxis()
ax.set_title("Constraint closure", loc="left", fontweight="bold")
ax.text(-0.16, 1.07, "B", transform=ax.transAxes, fontweight="bold", fontsize=10)
ax.grid(axis="x", color="#D6DCE5", linewidth=0.6)

# Panel C: complete trajectories from the matched full-factorial pool.
ax = axes[2]
series = [
    ("Random compact", compact_path, grey, "--", "o"),
    ("Random wide", wide_path, blue, "-", "s"),
    ("Pretrained wide", pretrained_path, green, "-", "^")
]
for name, source, color, linestyle, marker in series:
    updates, values = joint_trace(source)
    label = {"Random compact": "Compact", "Random wide": "Wide", "Pretrained wide": "Pretrained"}[name]
    ax.plot(updates, values, label=label, color=color, linestyle=linestyle, marker=marker, markersize=3.5, linewidth=1.4)
ax.axhline(64, color="#222222", linewidth=0.8, linestyle=":")
ax.set_xlim(0, 8000)
ax.set_ylim(-2, 68)
ax.set_xlabel("Optimizer updates")
ax.set_ylabel("Complete joint readouts (of 64)")
ax.set_title("Factorial acquisition", loc="left", fontweight="bold")
ax.text(-0.13, 1.07, "C", transform=ax.transAxes, fontweight="bold", fontsize=10)
ax.grid(color="#D6DCE5", linewidth=0.6)
ax.legend(frameon=False, loc="upper right", bbox_to_anchor=(1.0, 0.80))

for output in [HERE / "fig8_data_determination.pdf", HERE / "fig8_data_determination.png"]:
    if output.suffix == ".png":
        fig.savefig(output, dpi=360, facecolor="white")
    else:
        fig.savefig(output, facecolor="white")
plt.close(fig)

