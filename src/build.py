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
from data import ALSO, GROUPS, MATERIALS, STEPS  # noqa: E402
from story import SCENES, USES, india, metal_more, metal_sample, plant  # noqa: E402

V = '79'   # cache-busting version for css/js: bump after changing them
E = html.escape
ARR = '<svg class="arr" viewBox="0 0 16 16" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'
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


def per_material(fn):
    """Text that changes with the material picked: one span per material, CSS shows the one in use."""
    return ''.join(f'<span class="m-{m["key"]}">{E(fn(m))}</span>' for m in MATERIALS)


def ticker():
    words = [m['name'] for m in MATERIALS + ALSO] + [t for _, t, _ in GROUPS] + [i for _, _, items in GROUPS for i in items]
    seen, out = set(), []
    for w in words:
        if w not in seen:
            seen.add(w); out.append(w)
    return ''.join(f'<span>{E(w)}</span><i></i>' for w in out)


def lerp_hex(a, b, t):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x + (y - x) * t):02x}' for x, y in zip(pa, pb))


def material_css():
    """Each material's colour ramp (16 shading bands), its background, and which names to show."""
    out = []
    for m in MATERIALS:
        r, n = m['ramp'], 16
        bands = []
        for i in range(n):
            f = i / (n - 1) * (len(r) - 1); k = min(int(f), len(r) - 2)
            bands.append(f'--m{i}:{lerp_hex(r[k], r[k + 1], f - k)}')
        out.append(f'.story[data-metal="{m["key"]}"]{{{";".join(bands)};--sbg:{m["bg"]};--sbg2:{m["bg2"]}}}')
        out.append(f'.story[data-metal="{m["key"]}"] .m-{m["key"]}{{display:inline}}')
    out.append('.story [class^="m-"]{display:none}')
    out.append(''.join(f'.s{i}{{fill:var(--m{i});stroke:var(--m{i})}}.b{i}{{fill:var(--b{i});stroke:var(--b{i})}}' for i in range(16)))
    red = ['#3d0d12', '#5e141c', '#7d1c26', '#9c2a33', '#bd4a50', '#e08a8c']                # chimney bands: brand maroon
    out.append(''.join(f'.sr{i}{{fill:{c};stroke:{c}}}' for i, c in enumerate(lerp_hex(red[min(int(f), 4)], red[min(int(f), 4) + 1], f - min(int(f), 4)) for f in (j / 15 * 5 for j in range(16)))))
    return '<style>' + ''.join(out) + '</style>'


def metals():
    return ''.join(f'<button type="button" data-metal-set="{m["key"]}" aria-pressed="{"true" if i == 0 else "false"}" style="--sw:{m["ramp"][3]}"><i></i><b>{E(m["code"])}</b><span>{E(m["name"])}</span></button>'
                   for i, m in enumerate(MATERIALS)) + '<a href="#more-metals" data-metal-more><i></i><b>More metals</b><span>Non-ferrous metals</span></a>'


def pick():
    """The metal choice: big cards that shrink into the switch as you scroll. Their labels match the switch buttons."""
    lab = lambda sw, b, s: f'<span class="pick__lab" style="--sw:{sw}"><i></i><b>{E(b)}</b><small>{E(s)}</small></span>'
    out = [f'<div class="pick__slot"><button type="button" class="pick__card" data-pick="{m["key"]}" style="{bands(m["ramp"])}"><span class="pick__pic">{metal_sample()}</span>{lab(m["ramp"][3], m["code"], m["name"])}</button></div>'
           for m in MATERIALS]
    out.append(f'<div class="pick__slot"><a class="pick__card" href="#more-metals" data-pick="more"><span class="pick__pic">{metal_more([bands(m["ramp"]) for m in ALSO])}</span>'
               f'{lab("#c98a4b", "More metals", "Non-ferrous metals")}</a></div>')
    return ''.join(out)


def bands(r, n=16, var='m'):
    out = []
    for i in range(n):
        f = i / (n - 1) * (len(r) - 1); k = min(int(f), len(r) - 2)
        out.append(f'--{var}{i}:{lerp_hex(r[k], r[k + 1], f - k)}')
    return ';'.join(out)


def also():
    """The other materials: each metal drawn where it is mainly used, its name, and the same product range."""
    rng = ', '.join(t for _, t, _ in GROUPS)
    def style(m):
        return bands(m['ramp']) + (';' + bands(m['ramp2'], var='b') if 'ramp2' in m else '')
    return ''.join(f'<li style="{style(m)}"><div class="also__pic">{USES[m["key"]]()}</div><span class="mono">0{i}</span>'
                   f'<h3>{E(m["name"])}</h3><p class="also__use">{E(m["use"])}</p><p>{E(rng)}</p></li>' for i, m in enumerate(ALSO, 1))


def story():
    groups = {g[0]: g for g in GROUPS}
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
            _, title, items = groups[key]
            if key == 'fittings':
                title_html = f'We also supply pipe fittings'
            else:
                title_html = E(title)
            items_html = ''.join(f'<li data-at="{at}">{E(i)}</li>' for i, at in zip(items, ats))
            note_html = f'<p class="scene__note">{E(note[0])}</p>' if note else ''
            caps.append(f'''
        <div class="scene__cap" data-from="{p0}" data-to="{p1}">
          <p class="scene__no mono">0{n} / 0{len(GROUPS)} · {E(KICKERS[key])}</p>
          <p class="scene__mat">{per_material(lambda m: m['name'] + ' ' + title)}</p>
          <h2>{title_html}</h2>{note_html}
          <ul class="scene__items">{items_html}</ul>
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
    return ''.join(f'<a href="#p-{key}" data-chapter="p-{key}"><i></i>{E(t)}</a>' for key, t, _ in GROUPS)


def steps():
    return ''.join(f'<li><span class="mono">{i:02d}</span>{E(t)}</li>' for i, t in enumerate(STEPS, 1))


def build_html():
    src = open(os.path.join(HERE, 'index.src.html')).read()
    blocks = dict(v=V, arr=ARR, ticker=ticker(), story=story(), chapters=chapters(), india=india(bands(MATERIALS[0]['ramp'])), pick=pick(), sample=metal_sample(), steps=steps(),
                  metals=metals(), material_css=material_css(),
                  options=''.join(f'<option>{E(n)}</option>' for n in [m['name'] for m in MATERIALS + ALSO]),
                  also=also(), plant=plant(), metal_name=per_material(lambda m: m['code'] + ' · ' + m['name']))
    out = re.sub(r'\{\{(\w+)\}\}', lambda m: blocks[m.group(1)], src)
    open(os.path.join(ROOT, 'index.html'), 'w').write(out)


if __name__ == '__main__':
    build_html()
    print('built index.html (v' + V + ')')
