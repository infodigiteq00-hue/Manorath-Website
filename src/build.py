#!/usr/bin/env python3
"""Builds the Manorath site.

Fills src/index.src.html with the product story (drawn by src/story.py and
src/iso.py from the lists in src/data.py) and writes index.html.

Run it after editing anything in src/:   python3 src/build.py
"""
import html, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from data import PORTFOLIOS, STEPS  # noqa: E402
from story import SCENES, routes  # noqa: E402

V = '65'   # cache-busting version for css/js: bump after changing them
E = html.escape
ARR = '<svg class="arr" viewBox="0 0 16 16" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'
SS, MS = PORTFOLIOS['ss']['groups'], PORTFOLIOS['ms']['groups']
# a line at the bottom of each scene: how these products work together on a site
USED = {
    'pipe': 'Pipes carry the line: round for flow, square and hexagonal for frames and fabrication.',
    'fittings': 'Pipe + elbow + tee + flange + nut-bolts = one complete, sealed pipe line.',
    'angles': 'Angles and channels frame the pipe rack that carries your lines.',
    'sheets': 'Sheets and plates clad and line; chequered plate for walkways, perforated sheet for screens and vents.',
    'bars': 'Bars are machined into shafts, pins and fasteners that hold everything together.',
}
KICKERS = {
    'pipe': 'It starts with the pipe',
    'fittings': 'Pipes need fittings',
    'angles': 'Then the steel that holds it up',
    'sheets': 'Then the flat products',
    'bars': 'And on their own',
}


def both(a, b):
    """Text that differs between the two portfolios: CSS shows the one in use."""
    return E(a) if a == b else f'<span class="m-ss">{E(a)}</span><span class="m-ms">{E(b)}</span>'


def ticker():
    words = []
    for (_, t, items), (_, t2, _) in zip(SS, MS):
        words += [t, t2] + items
    seen, out = set(), []
    for w in words:
        if w not in seen:
            seen.add(w); out.append(w)
    return ''.join(f'<span>{E(w)}</span><i></i>' for w in out)


def story():
    groups = {g[0]: (g, m) for g, m in zip(SS, MS)}
    out, n, seen = [], 0, set()
    for make in SCENES:
        scene = make()
        vb, parts = scene.html()
        caps, spans = [], {}
        for key, ats, p0, p1, *note in scene.phases:
            if key not in seen:
                seen.add(key); n += 1
            lo, hi = spans.get(key, (p0, p1))
            spans[key] = (min(lo, p0), max(hi, p1))
            (_, t_ss, it_ss), (_, t_ms, it_ms) = groups[key]
            title = both(t_ss, t_ms)
            if key == 'fittings':
                title = f'We also supply pipe fittings<small>{both(t_ss, t_ms)}</small>'
            items = ''.join(f'<li data-at="{at}">{both(a, b)}</li>' for a, b, at in zip(it_ss, it_ms, ats))
            note_html = f'<p class="scene__note">{E(note[0])}</p>' if note else ''
            caps.append(f'''
        <div class="scene__cap" data-from="{p0}" data-to="{p1}">
          <p class="scene__no mono">0{n} / 0{len(SS)} · {E(KICKERS[key])}</p>
          <h2>{title}</h2>{note_html}
          <ul class="scene__items">{items}</ul>
        </div>''')
        used = ''.join(f'<p class="scene__used" data-from="{a}" data-to="{b}"><b class="mono">Used together</b>{E(USED[k])}</p>' for k, (a, b) in spans.items())
        out.append(f'''
    <section class="scene scene--{scene.key}" data-scene style="--h:{scene.height}">
      {''.join(f'<i class="scene__anchor" id="p-{k}" style="top:{a * 100:.0f}%;height:{(b - a) * 100:.0f}%"></i>' for k, (a, b) in spans.items())}
      <div class="scene__stage">
        <div class="scene__caps">{''.join(caps)}
        </div>
        <div class="scene__art" data-vb="{vb[2]:.0f} {vb[3]:.0f}">{parts}</div>
        {used}
      </div>
    </section>''')
    return ''.join(out)


def chapters():
    return ''.join(f'<a href="#p-{key}" data-chapter="p-{key}"><i></i>{both(t, t2)}</a>' for (key, t, _), (_, t2, _) in zip(SS, MS))


def steps():
    return ''.join(f'<li><span class="mono">{i:02d}</span>{E(t)}</li>' for i, t in enumerate(STEPS, 1))


def build_html():
    src = open(os.path.join(HERE, 'index.src.html')).read()
    blocks = dict(v=V, arr=ARR, ticker=ticker(), story=story(), chapters=chapters(), routes=routes(), steps=steps(),
                  options=''.join(f'<option>{E(p["name"])}</option>' for p in PORTFOLIOS.values()))
    out = re.sub(r'\{\{(\w+)\}\}', lambda m: blocks[m.group(1)], src)
    open(os.path.join(ROOT, 'index.html'), 'w').write(out)


if __name__ == '__main__':
    build_html()
    print('built index.html (v' + V + ')')
