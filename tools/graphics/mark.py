"""Draw the Human Network Lab mark: a small network on a deep-brown disc,
in the banner palette. Writes mark.svg (navbar) and icon.png (favicon, 512 px).

    python3 tools/graphics/mark.py OUTDIR
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, PathPatch
from matplotlib.path import Path as MPath

DISC, RING = "#2a1d12", "#b08a3a"
THREADS = ["#c9a55a", "#e8925a", "#d8b43c", "#6f8f8c"]
NODE, HUB = "#f7eccc", "#f0d98a"

# Nodes around a central hub, spread evenly but not symmetrically, so the
# mark sits balanced in its circle.
import math
_ring = [(100, 0.56), (172, 0.60), (238, 0.55), (312, 0.60), (28, 0.57)]
nodes = {"c": (0.0, 0.0)}
for k, (deg, r) in zip("abdef", _ring):
    nodes[k] = (r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)))
hub = "c"
edges = [("c", "a", 0.16), ("c", "b", -0.18), ("c", "d", 0.17), ("c", "e", -0.15), ("c", "f", 0.18),
         ("a", "b", -0.22), ("d", "e", -0.22), ("f", "a", -0.24)]


def curve(p, q, bend):
    (x0, y0), (x1, y1) = p, q
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    nx, ny = -(y1 - y0), (x1 - x0)
    cx, cy = mx + bend * nx, my + bend * ny
    return MPath([(x0, y0), (cx, cy), (x1, y1)], [MPath.MOVETO, MPath.CURVE3, MPath.CURVE3])


def draw(out_svg, out_png):
    fig = plt.figure(figsize=(2, 2), dpi=256)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-1, 1); ax.set_ylim(-1, 1); ax.set_aspect("equal"); ax.axis("off")
    fig.patch.set_alpha(0)
    ax.add_patch(Circle((0, 0), 0.97, facecolor=DISC, edgecolor=RING, linewidth=2.2))
    for i, (u, v, bend) in enumerate(edges):
        ax.add_patch(PathPatch(curve(nodes[u], nodes[v], bend), facecolor="none",
                               edgecolor=THREADS[i % len(THREADS)], linewidth=3.2,
                               alpha=0.95, capstyle="round"))
    for k, (x, y) in nodes.items():
        r = 0.13 if k == hub else 0.075
        ax.add_patch(Circle((x, y), r, facecolor=HUB if k == hub else NODE,
                            edgecolor=DISC, linewidth=1.2, zorder=5))
    fig.savefig(out_svg, transparent=True)
    fig.savefig(out_png, transparent=True, dpi=256)
    plt.close(fig)


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    draw(out / "mark.svg", out / "icon.png")
    print(out / "mark.svg", out / "icon.png")
