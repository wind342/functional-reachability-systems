"""Vector method diagram; schematic only, no empirical values or fitted claims."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = Path(__file__).resolve().parent
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "pdf.fonttype": 42, "ps.fonttype": 42})
fig, ax = plt.subplots(figsize=(7.1, 1.85), facecolor="white")
fig.subplots_adjust(left=.015, right=.985, top=.98, bottom=.04)
ax.set(xlim=(0, 10), ylim=(0, 2.4))
ax.axis("off")

centers = [1.16, 3.72, 6.28, 8.84]
headings = ["Specify the function", "Compile relations", "Train jointly", "Accept the function"]
details = ["Required readouts\nAllowed variation", "Variation / invariance\nRemoval / scope",
           "Complete control groups\nShared computation", "Complete outputs\nDeclared domain"]
boxes = []
for i, (x, title, detail) in enumerate(zip(centers, headings, details)):
    color = "#0072B2" if i < 3 else "#00876C"
    box = FancyBboxPatch((x-1.08, 1.03), 2.16, 1.13,
                         boxstyle="round,pad=0.025,rounding_size=0.07",
                         facecolor="#F5F8FA" if i < 3 else "#F0F8F5",
                         edgecolor=color, linewidth=1.05, zorder=3)
    ax.add_patch(box)
    a = ax.text(x, 1.85, title, ha="center", va="center", fontsize=8.5,
                color="#172B3A", fontweight="bold", zorder=4)
    b = ax.text(x, 1.39, detail, ha="center", va="center", fontsize=8.1,
                linespacing=1.6, color="#344451", zorder=4)
    boxes.append((box, a, b))
for x1, x2 in zip(centers[:-1], centers[1:]):
    ax.add_patch(FancyArrowPatch((x1+1.12, 1.6), (x2-1.12, 1.6),
                                arrowstyle="-|>", mutation_scale=9,
                                linewidth=1.0, color="#526572", zorder=2))
# A single explicit feedback loop; arrow and label occupy their own row.
ax.plot([8.84, 8.84, 3.72], [1.0, .27, .27], color="#526572", linewidth=1.0)
ax.add_patch(FancyArrowPatch((3.72, .27), (3.72, 1.0), arrowstyle="-|>",
                            mutation_scale=9, linewidth=1.0, color="#526572"))
ax.text(6.28, .52, "Unmet relation → diagnose and revise its group",
        ha="center", va="center", fontsize=8.2, color="#344451")
fig.canvas.draw()
renderer = fig.canvas.get_renderer()
for box, *texts in boxes:
    bounds = box.get_window_extent(renderer)
    for text in texts:
        t = text.get_window_extent(renderer)
        assert bounds.contains(t.x0, t.y0) and bounds.contains(t.x1, t.y1), text.get_text()
fig.savefig(HERE / "fig9_goal_directed_training.pdf", facecolor="white")
fig.savefig(HERE / "fig9_goal_directed_training.png", dpi=300, facecolor="white")
plt.close(fig)
print("PASS: vector workflow generated; all box labels fit")
