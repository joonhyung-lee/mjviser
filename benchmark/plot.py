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

fig, axes = plt.subplots(1, 3, figsize=(8.1, 1.47))
fig.subplots_adjust(left=0.012, right=0.988, bottom=0.04, top=0.668, wspace=0.065)
colors = ["#CCCCCC", "#CEFBD1"]
fig.text(0.012, 0.866, f"{a['vertices']:,} vertices", weight="bold", size=10)
fig.text(0.30, 0.866, f"Median of {len(a['ms'])} runs, each baseline = 100%", size=8.5)
fig.legend(
  [Patch(color=c) for c in colors],
  ["Before", "After"],
  ncols=2,
  frameon=False,
  loc="upper right",
  bbox_to_anchor=(0.99, 0.98),
  borderaxespad=0,
  handlelength=1.2,
  columnspacing=1,
  fontsize=9,
)
medians = np.array([np.median(row["ms"], axis=0) for row in (a, b)])
for ax, name, (old, new) in zip(
  axes, ["Color check", "Mesh merge", "Scene setup"], medians.T
):
  ratio = new / old
  ax.set_title(name, loc="left", size=10, pad=4)
  ax.barh([1, 0], [1, ratio], height=0.89, color=colors)
  ax.text(0.033, 1, f"{old:.1f} ms", va="center", size=10)
  # A sub-percent bar is too short to contain its value. Keep its true length.
  ax.text(
    0.033,
    0.14 if ratio < 0.3 else 0,
    f"{new:.2f} ms" if new < 1 else f"{new:.1f} ms",
    va="center",
    size=10,
  )
  ax.annotate(
    "",
    xy=(ratio, -0.16),
    xytext=(1, -0.16),
    arrowprops=dict(
      arrowstyle="->", color="#C9AEF7", lw=2.2, mutation_scale=13, shrinkA=2, shrinkB=2
    ),
  )
  ax.text(
    (1 + ratio) / 2,
    0.16,
    f"{ratio - 1:+.1%}".replace("-", "−"),
    ha="center",
    va="center",
    size=10,
  )
  ax.set(xlim=(0, 1), ylim=(-0.445, 1.445))
  ax.set_axis_off()
fig.savefig(root / "comparison.png", dpi=200)
