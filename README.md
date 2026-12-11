# Manorath Enterprises: website ("molten steel" version)

A static one-page site. To view it locally:

```bash
python3 -m http.server 5198 --directory manorath-site
```

Earlier versions are kept next to this folder: `manorath-site-classic/` (white one-page site with line-art backgrounds and the catalogue) and `manorath-site-multipage/` (the 11-page version).

## What's on the page

Hero (calm animated logo) → **Pan-India sourcing** (routes draw in toward "your site" as you scroll) → **Product story** with an S.S. / M.S. switch on the right: five scroll scenes (pipes → fittings assembling on a pipe → angles & channels becoming a pipe support → sheets & plates → bars). Scrolling down assembles each scene, scrolling up takes it apart. → **How we work** (one line) → **Contact**.

Products come from the client's list in `src/data.py`. The drawings are generated in Python (`src/iso.py`, `src/story.py`) as flat-shaded SVG; the S.S./M.S. switch only recolours them. `js/story.js` drives the scroll.

## Before going live

1. Fill in `CONTACT` at the top of `js/main.js` (phone, email, WhatsApp, address). Until then those lines stay hidden.
2. Have the client read the product descriptions and industry text in `src/data.py` (general trade knowledge written for the site).
3. Photos are Pexels stock (`assets/bg/CREDITS.txt`); swap in their own when available.

## Editing

Edit files in `src/`, then run:

```bash
python3 src/build.py
```

- `src/index.src.html`: the page; `{{name}}` blocks are filled from `src/data.py` (products, industries, steps, strengths, vision).
- `css/style.css`, `js/main.js` (contact, menu, list, catalogue, form), `js/fx.js` (sparks, cursor, logo tilt, hover effects, timed animations) are edited directly. Bump `V` in `src/build.py` after changing them.
