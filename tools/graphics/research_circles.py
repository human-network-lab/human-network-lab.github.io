"""Research-topic circles in the banner style: deep brown ground, soft colour
washes, blurred far threads, crisp near threads, nodes as points of light
(unlinked lit points on the lines in Polyrhythms and Flow state).
Each topic has its own thread colours and a motif:

  reorganization  modules: four clusters, dense inside, a few links between
  brainbody       a network above, slow breathing waves with heartbeats below,
                  threads bridging the two
  polyrhythms     a 3:2 Lissajous figure woven from many threads
  flow            many threads falling into one smooth current
  resilience      tangled on the left, recovering to calm flow on the right

Usage: python3 research_circles.py OUTDIR   (writes 600 px PNGs and _sheet.png)
"""
import io
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1]
S = 1200            # render size; saved at 600
C = S / 2

TOPICS = {
    "brain-network-reorganization": dict(
        wash=[(214, 160, 70), (180, 120, 50), (120, 110, 60)],
        far=["#7a5a34", "#8a6a3a", "#6d6a3c"], near=["#d8b43c", "#e2c464", "#c9a55a", "#f0d98a"]),
    "brain-body-interaction": dict(
        wash=[(170, 80, 60), (200, 120, 80), (120, 70, 60)],
        far=["#7a4434", "#8a5a40", "#6a4a3a"], near=["#e8925a", "#d8704a", "#e2c464", "#f2b08a"]),
    "polyrhythms": dict(
        wash=[(60, 110, 112), (90, 130, 120), (180, 130, 60)],
        far=["#3f6a68", "#4f7a70", "#6a6a50"], near=["#7fb3ab", "#a8d0c2", "#d8b43c", "#e2c464"],
        node_scale=3.5),   # unlinked nodes, so they get a size of their own
    "flow-state": dict(
        wash=[(220, 170, 80), (200, 140, 60), (240, 200, 120)],
        far=["#8a6a3a", "#9a7a44", "#7a5a34"], near=["#f0d98a", "#f3ecdc", "#e2c464", "#d8b43c"],
        node_scale=3.5),
    "stress-and-resilience": dict(
        wash=[(110, 120, 60), (150, 80, 50), (80, 110, 90)],
        far=["#5f6a3a", "#7a4a34", "#4f6a58"], near=["#b9cc8a", "#9cc4a0", "#e07a4e", "#d8954a", "#c9a55a"]),
}


def layer():
    fig = plt.figure(figsize=(S / 200, S / 200), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, S); ax.set_ylim(0, S); ax.axis("off")
    fig.patch.set_alpha(0); ax.patch.set_alpha(0)
    return fig, ax


def to_img(fig):
    buf = io.BytesIO(); fig.savefig(buf, format="png", transparent=True); plt.close(fig); buf.seek(0)
    return Image.open(buf).convert("RGBA")


def draw(ax, paths, cols, lw, alpha, rng):
    segs, colors, widths = [], [], []
    for pts in paths:
        c = cols[rng.integers(len(cols))]; w = rng.uniform(*lw)
        k = 8; idx = np.linspace(0, len(pts) - 1, k + 1).astype(int)
        for j in range(k):
            t = np.sin(np.pi * (j + 0.5) / k) ** 0.7
            segs.append(pts[idx[j]:idx[j + 1] + 1]); colors.append(c); widths.append(w * (0.25 + t))
    ax.add_collection(LineCollection(segs, colors=colors, linewidths=widths, alpha=alpha,
                                     capstyle="butt", joinstyle="round"))


def trace(angle_fn, rng, n, steps=170, step=8, region=None):
    paths = []
    for _ in range(n):
        if region:
            x, y = region(rng)
        else:
            x, y = rng.uniform(-100, S + 100), rng.uniform(-100, S + 100)
        pts = [(x, y)]
        for _ in range(steps):
            a = angle_fn(x, y)
            x, y = x + np.cos(a) * step, y + np.sin(a) * step
            pts.append((x, y))
        paths.append(np.array(pts))
    return paths


def smooth_noise(seed, freq=1.0):
    r = np.random.default_rng(seed)
    comps = [(r.normal(0, 1.4, 2) / 260 * freq, r.uniform(0, 2 * np.pi), r.uniform(0.4, 1)) for _ in range(5)]
    return lambda x, y: sum(a * np.sin(k[0] * x + k[1] * y + p) for k, p, a in comps)


# ---------- motifs: each returns (far_paths, near_paths, nodes, edges) ----------

def m_reorganization(rng):
    centers = np.array([(C - 230, C + 170), (C + 220, C + 200), (C - 170, C - 220), (C + 230, C - 170)])
    def ang(x, y):
        d = np.hypot(centers[:, 0] - x, centers[:, 1] - y); i = np.argmin(d)
        tx, ty = -(y - centers[i, 1]), x - centers[i, 0]
        return np.arctan2(ty, tx) + 0.35 * np.sin(x / 180) + (0.5 if d[i] > 230 else 0.15)
    far = trace(ang, rng, 140, steps=140)
    near = trace(ang, rng, 120, steps=110, region=lambda r: tuple(centers[r.integers(4)] + r.normal(0, 140, 2)))
    nodes, mod = [], []
    for m, c in enumerate(centers):
        for _ in range(4):
            nodes.append(c + rng.normal(0, 70, 2)); mod.append(m)
    P = np.array(nodes); mod = np.array(mod)
    E = [(i, j) for i in range(len(P)) for j in range(i + 1, len(P)) if mod[i] == mod[j] and rng.random() < 0.6]
    E += [(i, j) for i, j in [(0, 5), (6, 13), (9, 14), (3, 10)]]   # a few links between modules
    return far, near, P, E


def m_brainbody(rng):
    top_c = np.array([C, C + 230])
    def ang_top(x, y):
        tx, ty = -(y - top_c[1]), x - top_c[0]
        return np.arctan2(ty, tx) + 0.25 * np.sin(x / 160)
    far = trace(ang_top, rng, 120, steps=120, region=lambda r: tuple(top_c + r.normal(0, 260, 2)))
    near = trace(ang_top, rng, 80, steps=90, region=lambda r: tuple(top_c + r.normal(0, 170, 2)))
    xs = np.linspace(-50, S + 50, 300)
    def wave(x, ph=0.0):
        return C - 260 + 60 * np.sin(2 * np.pi * x / 800 + ph)
    for k in range(60):
        ph = rng.normal(0, 0.12); off = rng.normal(0, 18)
        y = wave(xs, ph) + off
        if k % 2 == 0:
            y = y + 22 * sum(np.exp(-((xs - b) / 14) ** 2) for b in np.arange(90, S, 190))
        (near if k < 34 else far).append(np.c_[xs, y])
    top = top_c + np.array([(-150, 40), (-60, 140), (70, 120), (160, 20), (90, -90), (-80, -80), (0, 30)])
    bx = np.array([260, 520, 760, 960])
    bot = np.c_[bx, wave(bx)]
    for t, b in zip(top[[0, 5, 4, 3]], bot):
        for _ in range(7):
            c1 = np.array([t[0] + rng.normal(0, 30), (t[1] + b[1]) / 2 + rng.normal(0, 30)])
            c2 = np.array([b[0] + rng.normal(0, 30), (t[1] + b[1]) / 2 - 40 + rng.normal(0, 30)])
            tt = np.linspace(0, 1, 70)[:, None]
            near.append((1 - tt) ** 3 * t + 3 * (1 - tt) ** 2 * tt * c1 + 3 * (1 - tt) * tt ** 2 * c2 + tt ** 3 * b)
    P = np.r_[top, bot]
    E = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (6, 1), (6, 3), (6, 5), (6, 2)]
    return far, near, P, E

def m_polyrhythms(rng):
    th = np.linspace(0, 2 * np.pi, 1000)
    near, far = [], []
    rings = [(170, 26, 2, 0.0), (285, 34, 3, 0.4), (395, 30, 4, 1.1)]   # nested rhythms 2, 3, 4 per cycle
    for R, a, m, ph in rings:
        for k in range(30):
            r = R + rng.normal(0, 6) + (a + rng.normal(0, 3)) * np.sin(m * th + ph + rng.normal(0, 0.04))
            pts = np.c_[C + r * np.cos(th), C + r * np.sin(th)]
            (near if k < 18 else far).append(pts)
    for k in range(30):   # faint cross-rhythm weaving between rings
        r = 290 + 120 * np.sin(3 * th + rng.normal(0, 0.05)) * np.sin(2 * th + 0.6)
        far.append(np.c_[C + r * np.cos(th), C + r * np.sin(th)])
    # lit beats on the rings: on each ring the crest nearest the top, and on the two
    # outer rings also the crest on the opposite side (five points in all)
    P = []
    for i, (R, a, m, ph) in enumerate(rings):
        crests = [(np.pi / 2 - ph) / m + 2 * np.pi * q / m for q in range(m)]
        dist = lambda t, ref: abs(np.angle(np.exp(1j * (t - ref))))
        t0 = min(crests, key=lambda t: dist(t, np.pi * 0.62))
        picks = [t0] + ([max(crests, key=lambda t: dist(t, t0))] if i > 0 else [])
        for t in picks:
            P.append((C + (R + a) * np.cos(t), C + (R + a) * np.sin(t)))
    return far, near, np.array(P), []

def m_flow(rng):
    noise = smooth_noise(9, 0.7)
    def ang(x, y):
        pull = -(y - (C + 120 * np.sin(x / 300))) / 420        # converge onto one current
        return 0.18 + np.clip(pull, -1.1, 1.1) + 0.12 * noise(x, y)
    far = trace(ang, rng, 160, steps=180, region=lambda r: (r.uniform(-150, C), r.uniform(-50, S + 50)))
    near = trace(ang, rng, 150, steps=200, region=lambda r: (r.uniform(-150, C - 100), r.uniform(100, S - 100)))
    # five lit points lying on threads inside the current, spaced apart
    P = []
    for _ in range(4000):
        p = near[rng.integers(len(near))]
        q = p[rng.integers(int(len(p) * 0.35), int(len(p) * 0.9))]
        if not (C - 220 < q[0] < S - 170 and abs(q[1] - (C + 120 * np.sin(q[0] / 300))) < 150):
            continue
        if P and min(np.hypot(*(np.array(P) - q).T)) < 150:
            continue
        P.append(q)
        if len(P) == 5:
            break
    return far, near, np.array(P), []


def m_resilience(rng):
    noise = smooth_noise(13, 2.4)
    def ang_tangle(x, y):
        k = np.clip(1.0 - (x - 100) / (S * 0.62), 0, 1) ** 1.3
        return noise(x, y) * 3.2 * k + 0.05
    def ang_calm(x, y):
        return 0.16 * np.sin(x / 150 + y / 260) + 0.05 * noise(x, y)
    tangled = trace(ang_tangle, rng, 170, steps=150, step=7, region=lambda r: (r.uniform(80, C - 40), r.uniform(220, S - 220)))
    calm = trace(ang_calm, rng, 90, steps=75, step=7, region=lambda r: (r.uniform(C - 20, C + 80), r.uniform(330, S - 330)))
    far = trace(ang_tangle, rng, 140, steps=160, step=7, region=lambda r: (r.uniform(0, C), r.uniform(0, S)))
    P = np.r_[np.c_[rng.uniform(230, 520, 6), rng.uniform(380, 820, 6)],
              np.c_[np.linspace(740, 1030, 4), np.full(4, C) + rng.normal(0, 8, 4)]]
    E = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (1, 4), (2, 6), (6, 7), (7, 8), (8, 9)]
    return far, (tangled, calm), P, E

MOTIFS = dict(zip(TOPICS, [m_reorganization, m_brainbody, m_polyrhythms, m_flow, m_resilience]))


def render(name, spec, seed):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:S, 0:S]
    r = np.hypot(xx - C, yy - C) / C
    inner, outer = np.array([52, 37, 24]), np.array([28, 20, 13])
    bg = (inner[None, None] * (1 - r[..., None] ** 1.4).clip(0, 1) + outer[None, None] * (r[..., None] ** 1.4).clip(0, 1))
    img = Image.fromarray(bg.astype(np.uint8), "RGB").convert("RGBA")

    fig, ax = layer()
    for col in spec["wash"]:
        for _ in range(2):
            ax.add_patch(matplotlib.patches.Ellipse((rng.uniform(250, S - 250), rng.uniform(250, S - 250)),
                                                    rng.uniform(450, 800), rng.uniform(300, 600),
                                                    angle=rng.uniform(0, 180), color=np.array(col) / 255,
                                                    alpha=0.32, linewidth=0))
    img = Image.alpha_composite(img, to_img(fig).filter(ImageFilter.GaussianBlur(90)))

    far, near, P, E = MOTIFS[name](rng)
    fig, ax = layer(); draw(ax, far, spec["far"], (2.5, 6.0), 0.30, rng)
    img = Image.alpha_composite(img, to_img(fig).filter(ImageFilter.GaussianBlur(7)))

    fig, ax = layer()
    if isinstance(near, tuple):
        draw(ax, near[0], spec["near"][2:], (0.8, 3.0), 0.55, rng)
        draw(ax, near[1], spec["near"][:2], (0.9, 3.4), 0.70, rng)
    else:
        draw(ax, near, spec["near"], (0.8, 3.2), 0.48, rng)
    if len(E):
        segs = []
        for i, j in E:
            a, b = P[i], P[j]; mid = (a + b) / 2 + rng.normal(0, 0.1, 2) * np.linalg.norm(b - a)
            tt = np.linspace(0, 1, 30)[:, None]
            segs.append((1 - tt) ** 2 * a + 2 * (1 - tt) * tt * mid + tt ** 2 * b)
        ax.add_collection(LineCollection(segs, colors=spec["near"][0], linewidths=0.8, alpha=0.30))
    deg = np.zeros(len(P))
    for i, j in E:
        deg[i] += 1; deg[j] += 1
    size = (6 + 5 * deg) * spec.get("node_scale", 1.0)
    near_img = to_img(fig)
    img = Image.alpha_composite(img, near_img)
    if len(P):
        # nodes as points of light: a soft halo in the topic colour, then a small warm core
        fig, ax = layer()
        ax.scatter(P[:, 0], P[:, 1], s=size * 60, c=spec["near"][0], linewidths=0, alpha=0.55)
        img = Image.alpha_composite(img, to_img(fig).filter(ImageFilter.GaussianBlur(18)))
        fig, ax = layer()
        ax.scatter(P[:, 0], P[:, 1], s=size * 6, c="#fff4d6", linewidths=0, alpha=0.9)
        img = Image.alpha_composite(img, to_img(fig).filter(ImageFilter.GaussianBlur(2.5)))

    arr = np.asarray(img.convert("RGB")).astype(float) + rng.normal(0, 5, (S, S, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    # circular crop with a thin ochre rim
    mask = Image.new("L", (S, S), 0); ImageDraw.Draw(mask).ellipse((6, 6, S - 6, S - 6), fill=255)
    img.putalpha(mask)
    rim = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(rim).ellipse((8, 8, S - 8, S - 8), outline=(176, 138, 58, 150), width=5)
    img = Image.alpha_composite(img, rim)
    img = img.resize((600, 600), Image.LANCZOS)
    img.save(os.path.join(OUT, f"{name}.png"))
    return img


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    ims = [render(n, s, 21 + i) for i, (n, s) in enumerate(TOPICS.items())]
    sheet = Image.new("RGBA", (600 * len(ims) + 40 * (len(ims) + 1), 680), (247, 243, 234, 255))
    for i, im in enumerate(ims):
        sheet.alpha_composite(im, (40 + i * 640, 40))
    sheet.save(os.path.join(OUT, "_sheet.png"))
    print("ok")
