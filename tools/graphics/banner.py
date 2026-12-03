"""Homepage banner v3: depth through layers.

Layers, back to front:
  0  background gradient (deep brown, or near-black for the dark page)
  1  large soft colour washes (amber, terracotta, teal, olive), heavily blurred
  2  far threads, blurred (out of focus)
  3  mid threads, lightly blurred
  4  near threads, crisp, with the network (nodes, edges, glowing hubs)
  5  fine grain
Usage: python3 banner.py OUTDIR [brown|black] [seed]   (the site uses seed 11)
"""
import io
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from PIL import Image, ImageFilter

OUT, MODE = sys.argv[1], sys.argv[2]
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 11
W, H = 3600, 1000

if MODE == "brown":
    BG_L, BG_R = (44, 31, 20), (30, 21, 14)          # warm umber, darker to the right
else:
    BG_L, BG_R = (26, 23, 16), (20, 18, 12)          # site near-black

WASH = [((196, 132, 48), 0.55), ((160, 78, 44), 0.45), ((74, 110, 112), 0.42),
        ((120, 118, 60), 0.35), ((214, 170, 90), 0.40)]   # amber, terracotta, teal, olive, sand-gold
FAR = ["#7a5a34", "#4f6a68", "#8a4e30", "#6d6a3c", "#9a6a3a"]
MID = ["#b08a3a", "#c9a55a", "#a8603a", "#6f8f8c"]
NEAR = ["#d8b43c", "#e2c464", "#c9a55a", "#e8925a"]
HI = ["#f3ecdc", "#f0d98a"]
EDGE, NODE = "#f0d98a", "#f7eccc"


def field(x, y):
    r = np.random.default_rng(SEED)
    a = 0.0
    for _ in range(5):
        kx, ky = r.normal(0, 1.6, 2) / 900
        ph = r.uniform(0, 2 * np.pi)
        a = a + np.sin(kx * x * 6 + ky * y * 6 + ph) * r.uniform(0.4, 1.0)
    return a


def layer():
    fig = plt.figure(figsize=(W / 200, H / 200), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    fig.patch.set_alpha(0); ax.patch.set_alpha(0)
    return fig, ax


def to_img(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", transparent=True)
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGBA")


def strands(ax, rng, n, x0, x1, cols, lw, alpha, steps=230, step=9, y_off=0.0):
    paths, segs, colors, widths = [], [], [], []
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(-80, H + 80)
        pts = [(x, y)]
        for _ in range(steps):
            a = field(x, y + y_off) * 1.2
            x, y = x + np.cos(a) * step, y + np.sin(a) * step * 0.55
            pts.append((x, y))
        pts = np.array(pts); paths.append(pts)
        c = cols[rng.integers(len(cols))]; w = rng.uniform(*lw)
        k = 8; idx = np.linspace(0, len(pts) - 1, k + 1).astype(int)
        for j in range(k):
            t = np.sin(np.pi * (j + 0.5) / k) ** 0.7
            segs.append(pts[idx[j]:idx[j + 1] + 1]); colors.append(c); widths.append(w * (0.25 + t))
    ax.add_collection(LineCollection(segs, colors=colors, linewidths=widths, alpha=alpha,
                                     capstyle="butt", joinstyle="round"))
    return paths


def network(ax, rng, paths, n_nodes=44, k=3, xmin=0.50):
    pts, sid, tries = [], [], 0
    while len(pts) < n_nodes and tries < 40000:
        tries += 1
        si = rng.integers(len(paths)); p = paths[si]
        q = p[rng.integers(int(len(p) * 0.15), int(len(p) * 0.85))]
        if not (W * xmin < q[0] < W * 0.985 and H * 0.07 < q[1] < H * 0.93):
            continue
        if pts and np.min(np.hypot(*(np.array(pts) - q).T)) < 130:
            continue
        pts.append(q); sid.append(si)
    P, S = np.array(pts), np.array(sid)
    D = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1]); np.fill_diagonal(D, np.inf)
    E = set()
    for i in range(len(P)):
        cand = [j for j in np.argsort(D[i]) if S[j] != S[i] and D[i, j] < 420][:k]
        for j in cand[: rng.integers(1, k + 1)]:
            E.add((min(i, j), max(i, j)))
    for _ in range(9):
        i, j = rng.choice(len(P), 2, replace=False)
        if 550 < D[i, j] < 1400:
            E.add((min(i, j), max(i, j)))
    deg = np.zeros(len(P))
    for i, j in E:
        deg[i] += 1; deg[j] += 1
    segs, ws = [], []
    for i, j in E:
        a, b = P[i], P[j]
        mid = (a + b) / 2 + rng.normal(0, 0.10, 2) * np.linalg.norm(b - a)
        t = np.linspace(0, 1, 30)[:, None]
        segs.append((1 - t) ** 2 * a + 2 * (1 - t) * t * mid + t ** 2 * b)
        ws.append(0.5 + 0.12 * (deg[i] + deg[j]))
    ax.add_collection(LineCollection(segs, colors=EDGE, linewidths=np.array(ws) * 0.8, alpha=0.28))
    size = 7 + 7 * deg ** 1.3
    hubs = np.argsort(deg)[-6:]
    return P, size, hubs


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(SEED)
    # 0 background gradient
    g = np.linspace(0, 1, W)[None, :, None]
    bg = (np.array(BG_L)[None, None, :] * (1 - g) + np.array(BG_R)[None, None, :] * g)
    bg = np.repeat(bg, H, axis=0).astype(np.uint8)
    img = Image.fromarray(bg, "RGB").convert("RGBA")

    # 1 colour washes: big soft ellipses, blurred hard
    fig, ax = layer()
    for (col, a) in WASH:
        for _ in range(2):
            cx, cy = rng.uniform(W * 0.45, W * 1.0), rng.uniform(H * 0.0, H * 1.0)
            ax.add_patch(matplotlib.patches.Ellipse((cx, cy), rng.uniform(600, 1300), rng.uniform(300, 700),
                                                    angle=rng.uniform(-25, 25), color=np.array(col) / 255,
                                                    alpha=a * 0.55, linewidth=0))
    wash = to_img(fig).filter(ImageFilter.GaussianBlur(140))
    img = Image.alpha_composite(img, wash)

    # 2 far threads, out of focus
    fig, ax = layer()
    strands(ax, rng, 220, W * 0.36, W * 1.05, FAR, (2.0, 5.0), 0.26, y_off=180)
    img = Image.alpha_composite(img, to_img(fig).filter(ImageFilter.GaussianBlur(9)))

    # 3 mid threads, slightly soft
    fig, ax = layer()
    strands(ax, rng, 260, W * 0.40, W * 1.05, MID, (0.8, 2.6), 0.40, y_off=-90)
    img = Image.alpha_composite(img, to_img(fig).filter(ImageFilter.GaussianBlur(2.2)))

    # 4 near threads + network, crisp; hub glow as its own blurred layer
    fig, ax = layer()
    near = strands(ax, rng, 280, W * 0.50, W * 1.05, NEAR, (0.7, 3.0), 0.45)
    strands(ax, rng, 50, W * 0.58, W * 1.0, HI, (0.5, 1.2), 0.40)
    P, size, hubs = network(ax, rng, near)
    near_img = to_img(fig)
    img = Image.alpha_composite(img, near_img)
    # nodes as points of light, as in the research circles: a soft gold halo, then a small warm core
    fig, ax = layer()
    ax.scatter(P[:, 0], P[:, 1], s=size * 14, c="#e2b84a", linewidths=0, alpha=0.55)
    img = Image.alpha_composite(img, to_img(fig).filter(ImageFilter.GaussianBlur(16)))
    fig, ax = layer()
    ax.scatter(P[hubs, 0], P[hubs, 1], s=size[hubs] * 60, c="#f0c060", linewidths=0, alpha=0.35)
    img = Image.alpha_composite(img, to_img(fig).filter(ImageFilter.GaussianBlur(28)))
    fig, ax = layer()
    ax.scatter(P[:, 0], P[:, 1], s=size * 0.9, c="#fff4d6", linewidths=0, alpha=0.95)
    img = Image.alpha_composite(img, to_img(fig).filter(ImageFilter.GaussianBlur(2.0)))

    # 5 grain
    noise = rng.normal(0, 6, (H, W, 1)).repeat(3, axis=2)
    arr = np.clip(np.asarray(img.convert("RGB")).astype(float) + noise, 0, 255).astype(np.uint8)
    name = f"banner-{MODE}-s{SEED}.png"
    Image.fromarray(arr).save(os.path.join(OUT, name))
    print(name)


main()
