"""Homepage banner in motion.

Draws the banner of banner.py (same seed, same composition) as separate layers
and writes the markup that animates them:

  static/media/hero-motion-1/*.webp       the layers (base, far, mid, near threads)
  layouts/partials/hnl/hero-motion.html   markup and CSS, included by the slider block

What moves:
  - threads: each depth (far, mid, near) is split into two layers; each of the six
    wanders on its own closed, curved path with a slight turn and change of scale
  - the whole picture breathes: the two halves of the threads brighten and fade in
    a 3:2 polyrhythm (every 6 s and every 9 s)
  - the network is live: its links strengthen and weaken in two overlaid,
    incommensurate rhythms; impulses run in cascades of 3-4 hops from node to node,
    and a node lights up when an impulse reaches it
  - a large soft light wanders through the threads; the hue drifts slowly
Everything moves through transform and opacity only, so the browser's compositor
does the work. Hidden on narrow screens (the static JPEG stays); no motion for
visitors who ask their system to reduce motion.

Needs Python 3 with numpy, matplotlib and Pillow. Run from anywhere:
    python3 tools/graphics/banner_motion.py
Takes about a minute. When the layers change, bump VERSION so browsers fetch the
new files.
"""
import io
import math
import os
import random
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from PIL import Image, ImageFilter

SEED = 11                 # as the static banner (banner.py)
VERSION = 1               # media folder hero-motion-<VERSION>
K = 2                     # tempo: every duration below is multiplied by K seconds

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MEDIA = os.path.join(ROOT, "static", "media", f"hero-motion-{VERSION}")
URL = f"/media/hero-motion-{VERSION}"
PARTIAL = os.path.join(ROOT, "layouts", "partials", "hnl", "hero-motion.html")

W, H = 3600, 1000
BG = {"light": ((44, 31, 20), (30, 21, 14)), "dark": ((26, 23, 16), (20, 18, 12))}
WASH = [((196, 132, 48), 0.55), ((160, 78, 44), 0.45), ((74, 110, 112), 0.42),
        ((120, 118, 60), 0.35), ((214, 170, 90), 0.40)]
FAR = ["#7a5a34", "#4f6a68", "#8a4e30", "#6d6a3c", "#9a6a3a"]
MID = ["#b08a3a", "#c9a55a", "#a8603a", "#6f8f8c"]
NEAR = ["#d8b43c", "#e2c464", "#c9a55a", "#e8925a"]
HI = ["#f3ecdc", "#f0d98a"]
PX = 200 / 72             # matplotlib points -> figure pixels


# ---------------------------------------------------------------- drawing (as banner.py)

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


def strands2(axs, rng, n, x0, x1, cols, lw, alpha, steps=230, step=9, y_off=0.0):
    """banner.py's strands, with alternate threads drawn on two axes."""
    paths, buckets = [], [([], [], []), ([], [], [])]
    for i in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(-80, H + 80)
        pts = [(x, y)]
        for _ in range(steps):
            a = field(x, y + y_off) * 1.2
            x, y = x + np.cos(a) * step, y + np.sin(a) * step * 0.55
            pts.append((x, y))
        pts = np.array(pts); paths.append(pts)
        c = cols[rng.integers(len(cols))]; w = rng.uniform(*lw)
        segs, colors, widths = buckets[i % 2]
        k = 8; idx = np.linspace(0, len(pts) - 1, k + 1).astype(int)
        for j in range(k):
            t = np.sin(np.pi * (j + 0.5) / k) ** 0.7
            segs.append(pts[idx[j]:idx[j + 1] + 1]); colors.append(c); widths.append(w * (0.25 + t))
    for ax, (segs, colors, widths) in zip(axs, buckets):
        ax.add_collection(LineCollection(segs, colors=colors, linewidths=widths, alpha=alpha,
                                         capstyle="butt", joinstyle="round"))
    return paths


def network(rng, paths, n_nodes=44, k=3, xmin=0.50):
    """banner.py's network, returning nodes and edges instead of drawing them."""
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
    edges = []
    for i, j in E:
        a, b = P[i], P[j]
        mid = (a + b) / 2 + rng.normal(0, 0.10, 2) * np.linalg.norm(b - a)
        edges.append(dict(i=int(i), j=int(j), c=[float(mid[0]), float(H - mid[1])],
                          w=float(0.5 + 0.12 * (deg[i] + deg[j]))))
    size = 7 + 7 * deg ** 1.3
    hubs = [int(h) for h in np.argsort(deg)[-6:]]
    nodes = [dict(x=float(p[0]), y=float(H - p[1]), size=float(s)) for p, s in zip(P, size)]   # SVG y runs down
    return nodes, edges, hubs


def save(im, name, width=2880, quality=76):
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(os.path.join(MEDIA, name + ".webp"), quality=quality, method=6)


def render():
    os.makedirs(MEDIA, exist_ok=True)
    rng = np.random.default_rng(SEED)
    fig, ax = layer()
    for (col, a) in WASH:
        for _ in range(2):
            cx, cy = rng.uniform(W * 0.45, W * 1.0), rng.uniform(H * 0.0, H * 1.0)
            ax.add_patch(matplotlib.patches.Ellipse((cx, cy), rng.uniform(600, 1300), rng.uniform(300, 700),
                                                    angle=rng.uniform(-25, 25), color=np.array(col) / 255,
                                                    alpha=a * 0.55, linewidth=0))
    wash = to_img(fig).filter(ImageFilter.GaussianBlur(140))

    def two():
        return layer(), layer()

    (fa, aa), (fb, ab) = two()
    strands2((aa, ab), rng, 220, W * 0.36, W * 1.05, FAR, (2.0, 5.0), 0.26, y_off=180)
    far = [to_img(f).filter(ImageFilter.GaussianBlur(9)) for f in (fa, fb)]
    (fa, aa), (fb, ab) = two()
    strands2((aa, ab), rng, 260, W * 0.40, W * 1.05, MID, (0.8, 2.6), 0.40, y_off=-90)
    mid = [to_img(f).filter(ImageFilter.GaussianBlur(2.2)) for f in (fa, fb)]
    (fa, aa), (fb, ab) = two()
    near_paths = strands2((aa, ab), rng, 280, W * 0.50, W * 1.05, NEAR, (0.7, 3.0), 0.45)
    strands2((aa, ab), rng, 50, W * 0.58, W * 1.0, HI, (0.5, 1.2), 0.40)
    near = [to_img(fa), to_img(fb)]
    nodes, edges, hubs = network(rng, near_paths)

    noise = rng.normal(0, 6, (H, W, 1)).repeat(3, axis=2)
    for mode, (bl, br) in BG.items():
        g = np.linspace(0, 1, W)[None, :, None]
        bg = np.repeat(np.array(bl)[None, None, :] * (1 - g) + np.array(br)[None, None, :] * g, H, axis=0)
        img = Image.alpha_composite(Image.fromarray(bg.astype(np.uint8), "RGB").convert("RGBA"), wash)
        arr = np.clip(np.asarray(img.convert("RGB")).astype(float) + noise, 0, 255).astype(np.uint8)
        save(Image.fromarray(arr), f"base-{mode}")
    for ab, im in zip("AB", far):
        save(im, f"far{ab}", width=1440, quality=80)          # blurred anyway: half size
    for ab, im in zip("AB", mid):
        save(im, f"mid{ab}", quality=80)
    for ab, im in zip("AB", near):
        save(im, f"near{ab}", quality=72)
    return nodes, edges, hubs


# ---------------------------------------------------------------- motion

def wander(name, ax, ay, rot, sc, seed, n=36):
    """A smooth closed path: two sines per axis, a slow turn and a breath of scale."""
    r = random.Random(seed)
    ph = [r.uniform(0, 2 * math.pi) for _ in range(6)]
    fr = [r.choice([1, 2]) for _ in range(2)]
    steps = []
    for i in range(n + 1):
        t = i / n; w = 2 * math.pi * t
        x = ax * (0.75 * math.sin(w + ph[0]) + 0.25 * math.sin(fr[0] * 2 * w + ph[1]))
        y = ay * (0.7 * math.sin(w + ph[2]) + 0.3 * math.sin(3 * w + ph[3]))
        a = rot * math.sin(w + ph[4]); s = 1 + sc * (0.5 + 0.5 * math.sin(2 * w + ph[5]))
        steps.append(f"{t * 100:.2f}%{{transform:translate({x:.2f}px,{y:.2f}px) rotate({a:.3f}deg) scale({s:.4f})}}")
    return f"@keyframes hm-{name}{{" + "".join(steps) + "}"


def light_keyframes():
    r = random.Random(3); ph = [r.uniform(0, 6.283) for _ in range(5)]
    steps = []
    for q in range(41):
        t = q / 40; w = 2 * math.pi * t
        x = 38 * math.sin(w + ph[0]) + 12 * math.sin(2 * w + ph[1])
        y = 22 * math.sin(w + ph[2]) + 8 * math.sin(3 * w + ph[3])
        op = .55 + .45 * (0.5 + 0.5 * math.sin(2 * w + ph[4]))
        steps.append(f"{t * 100:.1f}%{{transform:translate({x:.1f}%,{y:.1f}%);opacity:{op:.2f}}}")
    return "@keyframes hm-light{" + "".join(steps) + "}"


def dur(t):
    return f"calc(var(--hm-k)*{t}s)"


def network_markup(nodes, edges, hubs):
    rnd = random.Random(7)
    pct = lambda v, tot: f"{v / tot * 100:.3f}%"
    blob = lambda cls, d: f'<i class="hm-{cls}" style="--d:{d:.1f}"></i>'
    VB = f'viewBox="0 0 {W} {H}" preserveAspectRatio="none"'

    def curve(u, v, c):
        a, b = nodes[u], nodes[v]
        return f'M{a["x"]:.1f} {a["y"]:.1f} Q{c[0]:.1f} {c[1]:.1f} {b["x"]:.1f} {b["y"]:.1f}'

    # links: five groups, each strengthening and weakening in two overlaid rhythms
    groups = [[] for _ in range(5)]
    for e in edges:
        groups[rnd.randrange(5)].append(f'<path d="{curve(e["i"], e["j"], e["c"])}" stroke-width="{e["w"] * 0.8 * PX:.2f}"/>')
    out = []
    for g, t, t2 in zip(groups, [10, 13, 16, 19, 23], [7, 11, 17, 5, 13]):
        d1, d2 = rnd.uniform(0, t), rnd.uniform(0, t2)
        out.append(f'<svg class="hm-eg" {VB} style="animation-duration:{dur(t)};animation-delay:calc(var(--hm-k)*-{d1:.1f}s)">'
                   f'<g class="hm-eg2" style="animation-duration:{dur(t2)};animation-delay:calc(var(--hm-k)*-{d2:.1f}s)">'
                   + "".join(g) + "</g></svg>")

    # impulses: cascades of 3-4 hops; each arrival lights the node, and the impulse
    # leaves it a moment later. Each chain fires twice per period at uneven times,
    # and the periods share no beat, so the network never ticks like a clock.
    adj = {}
    for e in edges:
        adj.setdefault(e["i"], []).append(e); adj.setdefault(e["j"], []).append(e)

    def length(u, v, c):
        a, b = nodes[u], nodes[v]; L = 0; px, py = a["x"], a["y"]
        for k in range(1, 21):
            t = k / 20
            x = (1 - t) ** 2 * a["x"] + 2 * (1 - t) * t * c[0] + t * t * b["x"]
            y = (1 - t) ** 2 * a["y"] + 2 * (1 - t) * t * c[1] + t * t * b["y"]
            L += math.hypot(x - px, y - py); px, py = x, y
        return L

    def walk(start, hops):
        path, seen, u = [], {start}, start
        for _ in range(hops):
            opts = [e for e in adj.get(u, []) if (e["j"] if e["i"] == u else e["i"]) not in seen]
            if not opts:
                break
            e = rnd.choice(opts); v = e["j"] if e["i"] == u else e["i"]
            path.append((u, v, e["c"])); seen.add(v); u = v
        return path

    SPEED, PAUSE = 800.0, 0.45
    kf, flashes = [], []
    starts = rnd.sample([n for n in adj if len(adj[n]) >= 2], 4)
    for ci, (st, P) in enumerate(zip(starts, [23, 29, 31, 37])):
        chain = walk(st, rnd.choice([3, 4]))
        travel = [max(.5, min(1.6, length(u, v, c) / SPEED)) for u, v, c in chain]
        span = sum(travel) + PAUSE * len(chain)
        f1 = rnd.uniform(0, P * .3); f2 = rnd.uniform(f1 + span + 3, P - span - 1)
        assert f2 > f1 + span, "chain firings overlap"
        t0 = 0.0
        for hi, ((u, v, c), tr) in enumerate(zip(chain, travel)):
            name = f"hm-c{ci}h{hi}"
            pts, fl = [(0, .08, 0)], [(0, 0, .85)]
            for f in (f1, f2):
                s0, s1 = f + t0, f + t0 + tr
                off = lambda t: .08 + (t - s0) / tr * (-1.08)
                pts += [(s0, .08, 0), (s0 + .12, off(s0 + .12), 1), (s1 - .1, off(s1 - .1), 1), (s1, -1, 0)]
                fl += [(s1 - .05, 0, .85), (s1 + .35, .95, 1), (s1 + 2.4, 0, 1.08)]
            pts.append((P, -1, 0)); fl.append((P, 0, 1.08))
            kf.append(f"@keyframes {name}{{" + "".join(
                f"{t / P * 100:.3f}%{{stroke-dashoffset:{o:.3f};opacity:{op}}}" for t, o, op in pts) + "}")
            kf.append(f"@keyframes {name}f{{" + "".join(
                f"{t / P * 100:.3f}%{{opacity:{op};transform:scale({sc})}}" for t, op, sc in fl) + "}")
            anim = f"animation:{name} {dur(P)} linear infinite"
            path = curve(u, v, c)
            out.append(f'<svg class="hm-sig" {VB}><path class="hm-sig-halo" pathLength="1" d="{path}" style="{anim}"/>'
                       f'<path class="hm-sig-core" pathLength="1" d="{path}" style="{anim}"/></svg>')
            b = nodes[v]
            flashes.append(f'<b class="hm-pt" style="left:{pct(b["x"], W)};top:{pct(b["y"], H)}">'
                           f'<b class="hm-flash" style="animation:{name}f {dur(P)} linear infinite">'
                           f'{blob("fl", 140)}{blob("fl-core", 46)}</b></b>')
            t0 += tr + PAUSE

    # nodes: steady points of light
    for i, n in enumerate(nodes):
        s = n["size"]
        hub = blob("hub", math.sqrt(s * 60) * PX + 100) if i in hubs else ""
        out.append(f'<b class="hm-pt" style="left:{pct(n["x"], W)};top:{pct(n["y"], H)}">'
                   f'{hub}{blob("halo", math.sqrt(s * 14) * PX + 68)}{blob("core", math.sqrt(s * 0.9) * PX + 6)}</b>')
    return "\n".join(out + flashes), "\n".join(kf)


CSS = """
.hm{--hm-k:%(K)s;position:absolute;inset:0;overflow:hidden;z-index:0;pointer-events:none}
.hm-layer{position:absolute;inset:-40px;background-size:cover;background-position:right center;background-repeat:no-repeat}
.hm-move{position:absolute;inset:0;will-change:transform;animation-timing-function:linear;animation-iteration-count:infinite}
.hm-base{background-image:url(%(URL)s/base-light.webp)}
.dark .hm-base{background-image:url(%(URL)s/base-dark.webp)}
.hm-farA{background-image:url(%(URL)s/farA.webp)}
.hm-farB{background-image:url(%(URL)s/farB.webp)}
.hm-midA{background-image:url(%(URL)s/midA.webp)}
.hm-midB{background-image:url(%(URL)s/midB.webp)}
.hm-nearA{background-image:url(%(URL)s/nearA.webp)}
.hm-nearB{background-image:url(%(URL)s/nearB.webp)}
.hm-m-farA{animation-name:hm-farA;animation-duration:calc(var(--hm-k)*53s);transform-origin:65%% 30%%}
.hm-m-farB{animation-name:hm-farB;animation-duration:calc(var(--hm-k)*67s);transform-origin:85%% 70%%;animation-delay:-20s}
.hm-m-midA{animation-name:hm-midA;animation-duration:calc(var(--hm-k)*41s);transform-origin:55%% 60%%;animation-delay:-7s}
.hm-m-midB{animation-name:hm-midB;animation-duration:calc(var(--hm-k)*47s);transform-origin:80%% 35%%;animation-delay:-30s}
.hm-m-nearA{animation-name:hm-nearA;animation-duration:calc(var(--hm-k)*31s);transform-origin:70%% 50%%}
.hm-m-nearB{animation-name:hm-nearB;animation-duration:calc(var(--hm-k)*37s);transform-origin:90%% 45%%;animation-delay:-12s}
/* the whole picture breathes: the two halves of the threads in 3:2, a quicker rise and a longer fall */
.hm-midA,.hm-nearA{animation:hm-breathe calc(var(--hm-k)*3s) infinite;will-change:opacity}
.hm-midB,.hm-nearB{animation:hm-breathe calc(var(--hm-k)*4.5s) infinite;will-change:opacity}
@keyframes hm-breathe{0%%{opacity:.7;animation-timing-function:ease-in-out}38%%{opacity:1;animation-timing-function:ease-in-out}100%%{opacity:.7}}
/* the network: every moving part is its own element */
.hm-netbox{overflow:visible;container-type:size}
.hm-net{position:absolute;right:0;top:50%%;transform:translateY(-50%%);width:max(100cqw,360cqh);aspect-ratio:3.6;container-type:inline-size}
.hm-net svg{position:absolute;inset:0;width:100%%;height:100%%;overflow:visible;fill:none;stroke-linecap:round}
.hm-eg{will-change:opacity;animation:hm-edge ease-in-out infinite alternate}
.hm-eg2{stroke:#f0d98a;stroke-opacity:.5;animation:hm-edge2 ease-in-out infinite alternate}
@keyframes hm-edge{from{opacity:.15}to{opacity:1}}
@keyframes hm-edge2{from{opacity:.5}to{opacity:1}}
.hm-sig path{stroke-dasharray:.08 3;opacity:0;will-change:opacity}
.hm-sig-halo{stroke:#e2b84a;stroke-opacity:.16;stroke-width:14}
.hm-sig-core{stroke:#f6dfa0;stroke-opacity:.75;stroke-width:4}
.hm-pt{position:absolute;width:0;height:0;display:block}
.hm-pt b{position:absolute;left:0;top:0;width:0;height:0;display:block;transform-origin:0 0;will-change:transform,opacity}
.hm-pt i{position:absolute;display:block;width:calc(var(--d)*100cqw/3600);aspect-ratio:1;border-radius:50%%;
  margin:calc(var(--d)*-50cqw/3600) 0 0 calc(var(--d)*-50cqw/3600)}
.hm-halo{background:radial-gradient(closest-side,rgba(226,184,74,.6),rgba(226,184,74,.28) 35%%,rgba(226,184,74,0))}
.hm-hub{background:radial-gradient(closest-side,rgba(240,192,96,.38),rgba(240,192,96,.14) 45%%,rgba(240,192,96,0))}
.hm-core{background:radial-gradient(closest-side,#fff4d6,rgba(255,244,214,.9) 55%%,rgba(255,244,214,0))}
.hm-flash{opacity:0}
.hm-fl{background:radial-gradient(closest-side,rgba(246,214,140,.7),rgba(226,184,74,.26) 40%%,rgba(226,184,74,0))}
.hm-fl-core{background:radial-gradient(closest-side,rgba(255,238,196,.85),rgba(255,238,196,.35) 50%%,rgba(255,238,196,0))}
/* a large soft light that wanders through the threads */
.hm-light{position:absolute;left:30%%;top:-10%%;width:55%%;height:120%%;mix-blend-mode:overlay;will-change:transform,opacity;
  background:radial-gradient(closest-side,rgba(255,206,130,.55),rgba(255,190,110,.22) 45%%,rgba(255,190,110,0));
  animation:hm-light calc(var(--hm-k)*41s) linear infinite}
/* slow drift of hue: two soft colour veils */
.hm-tint{position:absolute;inset:0;mix-blend-mode:color;opacity:0;will-change:opacity;animation:hm-tint ease-in-out infinite alternate}
.hm-t1{background:radial-gradient(60%% 90%% at 70%% 35%%,#c86a50,transparent 70%%);animation-duration:calc(var(--hm-k)*30s)}
.hm-t2{background:radial-gradient(55%% 85%% at 88%% 75%%,#4f8f96,transparent 70%%);animation-duration:calc(var(--hm-k)*40s);animation-delay:calc(var(--hm-k)*-20s)}
@keyframes hm-tint{from{opacity:0}to{opacity:.22}}
/* narrow screens keep the still banner; so does anyone who asks for less motion */
@media (max-width:767.98px){.hm{display:none}}
@media (prefers-reduced-motion:reduce){.hm *{animation:none!important}.hm-sig,.hm-flash{display:none}}
"""


def write_partial(nodes, edges, hubs):
    net, cascade_kf = network_markup(nodes, edges, hubs)
    moves = [("farA", 26, 14, 0.7, 0.020, 1), ("farB", 22, 16, -0.6, 0.018, 2),
             ("midA", 18, 11, 0.5, 0.012, 3), ("midB", 16, 12, -0.5, 0.012, 4),
             ("nearA", 10, 7, 0.3, 0.006, 5), ("nearB", 11, 7, -0.3, 0.006, 6)]
    kf = "\n".join([wander(*m) for m in moves] + [light_keyframes(), cascade_kf])
    css = CSS % {"K": K, "URL": URL}
    mv = lambda n, inner="": f'<div class="hm-move hm-m-{n}"><div class="hm-layer hm-{n}"></div>{inner}</div>'
    html = f"""{{{{/* Generated by tools/graphics/banner_motion.py: edit the script, not this file. */}}}}
<div class="hm" aria-hidden="true">
<div class="hm-layer hm-base"></div>
{mv("farA")}
{mv("farB")}
{mv("midA")}
{mv("midB")}
{mv("nearB")}
{mv("nearA", '<div class="hm-layer hm-netbox"><div class="hm-net">' + chr(10) + net + chr(10) + '</div></div>')}
<div class="hm-light"></div>
<div class="hm-tint hm-t1"></div>
<div class="hm-tint hm-t2"></div>
</div>
<style>{css}{kf}
</style>
"""
    body = html.split("\n", 1)[1]
    # Go templates only react to the double brace; keep it out of the generated text
    body = body.replace("{{", "{ {").replace("}}", "} }")
    os.makedirs(os.path.dirname(PARTIAL), exist_ok=True)
    with open(PARTIAL, "w") as f:
        f.write(html.split("\n", 1)[0] + "\n" + body)


if __name__ == "__main__":
    nodes, edges, hubs = render()
    write_partial(nodes, edges, hubs)
    print("layers in", os.path.relpath(MEDIA, ROOT), "| markup in", os.path.relpath(PARTIAL, ROOT),
          f"| {len(nodes)} nodes, {len(edges)} links")
