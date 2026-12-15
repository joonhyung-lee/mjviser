"""Plot the largest fixture after checking every geometry digest."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

root = Path(__file__).parent
before, after = (
  json.loads((root / f"{name}.json").read_text())["results"]
  for name in ("before", "after")
)
for a, b in zip(before, after, strict=True):
  assert a["vertices"] == b["vertices"] and a["sha256"] == b["sha256"]

fig, axes = plt.subplots(1, 3, figsize=(7.6, 2.08))
fig.subplots_adjust(left=0.03, right=0.975, bottom=0.22, top=0.68, wspace=0.18)
colors = ["#8795A9", "#007A72"]
fig.text(
  0.03, 0.89, f"{a['vertices']:,} vertices", color="#17283F", weight="bold", size=11
)
fig.legend(
  [Patch(color=c) for c in colors],
  ["Before", "After"],
  ncols=2,
  frameon=False,
  loc="upper right",
  bbox_to_anchor=(0.986, 1.0),
  handlelength=1,
  columnspacing=1.3,
  fontsize=9,
)
medians = np.array([np.median(row["ms"], axis=0) for row in (a, b)])
for ax, name, values in zip(
  axes, ["Color check", "Mesh merge", "Scene setup"], medians.T
):
  ax.set_title(name, loc="left", size=10, pad=6, color="#17283F")
  ax.barh([1, 0], values, height=0.55, color=colors)
  for y, v in zip([1, 0], values):
    ax.text(
      v + 0.035 * medians.max(),
      y,
      f"{v:.2f}" if v < 1 else f"{v:.1f}",
      va="center",
      color="#17283F",
      size=9,
    )
  reduction = 1 - values[1] / values[0]
  ax.annotate(
    f"↓ ({reduction:.1%})",
    xy=(values[1] + 0.035 * medians.max(), 0),
    xytext=(27, 0),
    textcoords="offset points",
    va="center",
    color=colors[1],
    weight="bold",
    fontsize=9,
  )
  ax.set(xlim=(0, medians.max() * 1.45), ylim=(-0.45, 1.45))
  ax.set_axis_off()
fig.text(
  0.03,
  0.065,
  f"Median ms, {len(a['ms'])} runs per case. Shared scale. Lower is faster.",
  size=8.5,
  color="#465770",
)
fig.savefig(root / "comparison.png", dpi=200)
