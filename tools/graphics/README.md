# Site graphics

The homepage banner and the five circles on the Research page are drawn by
these two scripts, in the site palette (deep brown, ochre, gold, with a few
accent colours). Nothing here is used by Hugo; the scripts only make images.

Needs Python 3 with numpy, matplotlib and Pillow.

## Banner

```bash
python3 tools/graphics/banner.py /tmp/hnl brown 11
python3 tools/graphics/banner.py /tmp/hnl black 11
```

`brown` is the banner on the light page, `black` the one on the dark page.
The number is the random seed: 11 is the version on the site, any other
number gives a new composition in the same style. The site uses JPEGs:

- `assets/media/hero-glow.jpg` ← brown (set in `content/_index.md`)
- `static/media/hero-glow-dark.jpg` ← black (swapped in by `assets/scss/custom.scss` in dark mode)

When the banner is redrawn, give the JPEGs new names (and update both places),
otherwise browsers keep the cached old image.

Convert with Pillow at 2880 px wide, quality 76 (about 280 KB each):
`im = Image.open(png).convert("RGB"); im.resize((2880, round(im.height * 2880 / im.width)), Image.LANCZOS).save(jpg, quality=76, optimize=True, progressive=True)`.

## Banner in motion

```bash
python3 tools/graphics/banner_motion.py
```

Draws the same banner (seed 11) as separate layers and writes the markup that
moves them: the threads drift on slow curved paths, the picture breathes in a
3:2 rhythm, the network's links strengthen and weaken, impulses run through it
in cascades and light each node they reach, a soft light wanders through the
threads and the hue drifts. Takes about a minute.

- `static/media/hero-motion-1/` ← the layers (WebP, about 1 MB in all)
- `layouts/partials/hnl/hero-motion.html` ← markup and CSS (generated; edit the script)
- `layouts/partials/blocks/slider.html` ← the theme's slider with one added line
  that includes the partial on the homepage's first slide

All movement is transform and opacity, so the browser's compositor does it.
Below 768 px the still banner (`hero-glow.jpg`) stays and no layer is downloaded;
visitors whose system asks for reduced motion see the layers standing still. The
tempo is `K` in the script (every duration is a multiple of it). When the layers
are redrawn, bump `VERSION` (new media folder) so browsers do not keep old files.

## Research circles

```bash
python3 tools/graphics/research_circles.py /tmp/hnl/circles
```

Writes one 600 px PNG per topic and `_sheet.png` with all five side by side.
The site uses them at 420 px in `static/media/research/` as `<topic>-glow-3.png` (bump the number at each redraw).
When a circle is redrawn, give the file a new name (and update
`content/research/index.md`), otherwise browsers keep showing the cached old image. Each topic has its colours in `TOPICS` and its motif in an `m_…`
function; a new topic needs one entry in each, plus a line in `MOTIFS`.

## Lab mark

```bash
python3 tools/graphics/mark.py /tmp/hnl/mark
```

Writes `mark.svg` and a 512 px `icon.png`. The site uses them as
`static/media/hnl-mark.svg` (beside the name in the navbar, set in
`assets/scss/custom.scss`) and `assets/media/icon.png` (browser tab icon).
`assets/media/sharing.jpg` (1200 × 630, the picture shown when a link to the
site is shared) is a crop of the right-hand part of `hero-glow.jpg`.
