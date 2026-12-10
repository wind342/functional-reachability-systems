from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


HERE = Path(__file__).resolve().parent
PDF_OUT = HERE / "fig6_reach_evolution.pdf"
PNG_OUT = HERE / "fig6_reach_evolution.png"

BLUE = "#0072B2"
ORANGE = "#D55E00"
GREEN = "#009E73"
GRAY = "#667085"
LINE = "#475467"
PALE = "#F7F8FA"
DARK = "#172033"


def box(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    *,
    edge: str = GRAY,
    face: str = "white",
    size: float = 5.6,
    weight: str = "normal",
    lw: float = 1.0,
) -> None:
    ax.add_patch(
        FancyBboxPatch(
            (x, y - h / 2),
            w,
            h,
            boxstyle="round,pad=0.012,rounding_size=0.045",
            facecolor=face,
            edgecolor=edge,
            linewidth=lw,
            zorder=2,
        )
    )
    ax.text(
        x + w / 2,
        y,
        text,
        ha="center",
        va="center",
        fontsize=size,
        fontweight=weight,
        color=DARK,
        linespacing=1.0,
        zorder=3,
    )


def arrow(
    ax,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    *,
    color: str = LINE,
    lw: float = 1.05,
    connectionstyle: str = "arc3",
) -> None:
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>",
            mutation_scale=7,
            linewidth=lw,
            color=color,
            connectionstyle=connectionstyle,
            shrinkA=1.5,
            shrinkB=1.5,
            zorder=1,
        )
    )


def pfh(ax, x: float, y: float, label: str, *, w: float = 1.12) -> None:
    """A complete P--F--H cell is one object; color marks the trainable sides."""
    h = 0.38
    ax.add_patch(
        FancyBboxPatch(
            (x, y - h / 2),
            w,
            h,
            boxstyle="round,pad=0.012,rounding_size=0.050",
            facecolor="white",
            edgecolor=GRAY,
            linewidth=1.05,
            zorder=2,
        )
    )
    ax.text(x + w / 2, y + 0.30, label, ha="center", va="center", fontsize=5.0, color=GRAY)
    cx = x + w / 2
    ax.text(cx - 0.30, y, "P", ha="center", va="center", fontsize=6.5, fontweight="bold", color=BLUE, zorder=3)
    ax.text(cx - 0.15, y, "→", ha="center", va="center", fontsize=6.2, color=LINE, zorder=3)
    ax.text(cx, y, "F", ha="center", va="center", fontsize=6.5, fontweight="bold", color=GRAY, zorder=3)
    ax.text(cx + 0.15, y, "→", ha="center", va="center", fontsize=6.2, color=LINE, zorder=3)
    ax.text(cx + 0.30, y, "H", ha="center", va="center", fontsize=6.5, fontweight="bold", color=ORANGE, zorder=3)


def panel(ax, y: float, letter: str, title: str, subtitle: str) -> None:
    ax.add_patch(
        FancyBboxPatch(
            (0.05, y - 0.43),
            11.90,
            0.86,
            boxstyle="round,pad=0.012,rounding_size=0.060",
            facecolor=PALE,
            edgecolor="#D6DBE1",
            linewidth=0.75,
            zorder=0,
        )
    )
    ax.text(0.25, y + 0.26, letter, fontsize=7.3, fontweight="bold", color=DARK, ha="left", va="center")
    ax.text(0.55, y + 0.26, title, fontsize=7.3, fontweight="bold", color=DARK, ha="left", va="center")
    ax.text(0.55, y - 0.27, subtitle, fontsize=5.0, color=GRAY, ha="left", va="center")


def shared_parallel_readout(ax, x: float, y: float, *, tied: bool) -> None:
    box(
        ax,
        x,
        y,
        0.93,
        0.38,
        "tied head" if tied else "shared head",
        edge=GREEN,
        face="#E9F7F2",
        size=5.1,
        weight="bold",
    )
    trunk_x = x + 1.10
    arrow(ax, x + 0.93, y, trunk_x, y, color=GREEN)
    ax.plot([trunk_x, trunk_x], [y - 0.25, y + 0.25], color=GREEN, lw=1.0, zorder=1)
    outputs = ((y + 0.24, r"$\hat y_1$"), (y, r"$\hat y_2$"), (y - 0.24, r"$\hat y_T$"))
    for oy, label in outputs:
        ax.plot([trunk_x, trunk_x + 0.24], [oy, oy], color=GREEN, lw=1.0, zorder=1)
        ax.text(trunk_x + 0.31, oy, label, ha="left", va="center", fontsize=5.2, color=DARK)
    ax.text(trunk_x + 0.08, y + 0.36, "same readout at every position", ha="center", va="center", fontsize=4.7, color=GRAY)


def draw_reach1(ax) -> None:
    y = 2.65
    panel(ax, y, "A", "Reach1", "one flattened state; one next-byte constraint per window")
    box(ax, 1.65, y, 1.12, 0.38, "256 bytes", edge=BLUE, face="#EAF4FB")
    box(ax, 3.05, y, 1.22, 0.38, "embed + flatten", edge=BLUE, face="#EAF4FB")
    arrow(ax, 2.77, y, 3.05, y)
    starts = (4.62, 6.02, 7.42)
    for index, start in enumerate(starts):
        pfh(ax, start, y, f"cell {index + 1}")
        if index == 0:
            arrow(ax, 4.27, y, start, y)
        if index < len(starts) - 1:
            arrow(ax, start + 1.12, y, starts[index + 1], y)
    box(ax, 9.15, y, 1.05, 0.38, "one head", edge=GREEN, face="#E9F7F2", weight="bold")
    arrow(ax, 8.54, y, 9.15, y)


def draw_reach15(ax) -> None:
    y = 1.65
    panel(ax, y, "B", "Reach1.5", "all byte positions remain distinct; readout is applied in parallel")
    box(ax, 1.42, y, 1.32, 0.38, r"$x_1,x_2,\ldots,x_T$", edge=BLUE, face="#EAF4FB")
    starts = (3.12, 4.52, 6.20, 7.88)
    labels = (r"source $t-1$", r"source $t-2$", r"$\cdots$", r"source $t-2{,}048$")
    for index, (start, label) in enumerate(zip(starts, labels)):
        pfh(ax, start, y, label)
        if index == 0:
            arrow(ax, 2.74, y, start, y)
        if index < len(starts) - 1:
            arrow(ax, start + 1.12, y, starts[index + 1], y)
    ax.text(5.93, y + 0.39, "12 serial causal cells", ha="center", va="center", fontsize=5.1, color=ORANGE)
    shared_parallel_readout(ax, 9.42, y, tied=False)
    arrow(ax, 9.00, y, 9.42, y)


def draw_reach2(ax) -> None:
    y = 0.65
    panel(ax, y, "C", "Reach2", "reversible token interface; repeated causal cells; one addressed terminal path")
    box(ax, 1.05, y, 0.88, 0.38, "token ids", edge=BLUE, face="#EAF4FB")
    box(ax, 2.18, y, 1.02, 0.38, "tied embed", edge=BLUE, face="#EAF4FB")
    arrow(ax, 1.93, y, 2.18, y)
    starts = (3.55, 4.87, 6.47)
    labels = (r"source $t-1$", r"source $t-2$", r"$\cdots\;t-2{,}048$")
    for index, (start, label) in enumerate(zip(starts, labels)):
        pfh(ax, start, y, label, w=1.04 if index < 2 else 1.18)
        if index == 0:
            arrow(ax, 3.20, y, start, y)
        if index < len(starts) - 1:
            width = 1.04 if index < 2 else 1.18
            arrow(ax, start + width, y, starts[index + 1], y)
    ax.text(5.35, y + 0.39, "12 serial causal cells", ha="center", va="center", fontsize=5.1, color=ORANGE)

    route_x = 7.98
    pfh(ax, route_x, y, "", w=1.12)
    arrow(ax, 7.65, y, route_x, y)
    box(
        ax,
        route_x - 0.05,
        y + 0.39,
        1.22,
        0.27,
        "constraint address\n" + r"$x_s=x_t\;\Rightarrow\;h_{s+1}$",
        edge=GREEN,
        face="#E9F7F2",
        size=4.8,
    )
    arrow(ax, route_x + 0.56, y + 0.255, route_x + 0.56, y + 0.18, color=GREEN)
    shared_parallel_readout(ax, 9.50, y, tied=True)
    arrow(ax, 9.10, y, 9.50, y)


def main() -> None:
    mpl.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 7.0,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )
    fig, ax = plt.subplots(figsize=(7.15, 3.45))
    ax.set_xlim(0, 12.15)
    ax.set_ylim(0.10, 3.10)
    ax.axis("off")
    draw_reach1(ax)
    draw_reach15(ax)
    draw_reach2(ax)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.98, bottom=0.02)
    fig.savefig(PDF_OUT, facecolor="white", bbox_inches="tight", pad_inches=0.02)
    fig.savefig(PNG_OUT, dpi=300, facecolor="white", bbox_inches="tight", pad_inches=0.02)
    print(PDF_OUT)
    print(PNG_OUT)


if __name__ == "__main__":
    main()
