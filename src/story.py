"""The product story: five scroll scenes drawn with iso.py, plus the pan-India routes.

Each part enters over a slice of its scene's scroll progress: `a` (start) and `w`
(width), coming from `move` (a world-space vector). Parts with `out` leave again
over (oa, ow) toward `away`. js/story.js sets every part's position from the
scroll position, so scrolling back up takes the assembly apart again.
"""
import html, math, random
from iso import Part, render, offset, floor_at, add, circle, rect, hexagon, angle_profile, channel_profile

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
NX, NY, NZ = (-1, 0, 0), (0, -1, 0), (0, 0, -1)
R_OUT, R_IN = 46, 38


def pipe_x(p, x0, x1, y=0, z=0, ro=R_OUT, ri=R_IN, open0=False, open1=False):
    """A pipe along X drawn as a solid shell: only the outside wall, and at an open end a rim with a dark bore."""
    p.extrude([circle(ro)], (x0, y, z), Z, Y, X, x1 - x0, caps=(False, False))
    for x, n, show in ((x0, NX, open0), (x1, X, open1)):
        if show:
            p.face([[(x, y + v, z + u) for u, v in circle(ro)], [(x, y + v, z + u) for u, v in circle(ri)][::-1]], n)
            p.face([[(x, y + v, z + u) for u, v in circle(ri)]], n, cls='h')
    return p


def pipe_y(p, y0, y1, x=0, z=0, ro=R_OUT, ri=R_IN, open1=True):
    p.extrude([circle(ro)], (x, y0, z), X, Z, Y, y1 - y0, caps=(False, False))
    if open1:
        p.face([[(x + u, y1, z + v) for u, v in circle(ro)], [(x + u, y1, z + v) for u, v in circle(ri)][::-1]], Y)
        p.face([[(x + u, y1, z + v) for u, v in circle(ri)]], Y, cls='h')
    return p


def hex_nut(p, x0, x1, y, z, r=17):
    return p.extrude([hexagon(r)], (x0, y, z), Z, Y, X, x1 - x0)


class Scene:
    def __init__(self, key, height, phases=None):
        self.key, self.height, self.parts = key, height, []
        self.phases = phases or [(key, [], 0, 1)]

    def add(self, part, a, w, move, out=None):
        """out: (oa, ow, away) to leave again later in the scene."""
        self.parts.append((part, a, w, move, out))
        return part

    def html(self):
        rendered = [(render(p), a, w, mv, out) for p, a, w, mv, out in self.parts]
        x0 = min(r[0][1][0] for r in rendered); y0 = min(r[0][1][1] for r in rendered)
        x1 = max(r[0][1][2] for r in rendered); y1 = max(r[0][1][3] for r in rendered)
        pad = 50
        vb = (x0 - pad, y0 - pad, x1 - x0 + 2 * pad, y1 - y0 + 2 * pad)
        out_html = []
        for (svg, _), a, w, mv, out in rendered:
            dx, dy = offset(mv)
            attrs = f'data-a="{a}" data-w="{w}" data-dx="{dx}" data-dy="{dy}"'
            if out:
                odx, ody = offset(out[2])
                attrs += f' data-oa="{out[0]}" data-ow="{out[1]}" data-odx="{odx}" data-ody="{ody}"'
            out_html.append(f'<svg class="part" viewBox="{vb[0]:.0f} {vb[1]:.0f} {vb[2]:.0f} {vb[3]:.0f}" {attrs} aria-hidden="true">{svg}</svg>')
        return vb, ''.join(out_html)


# ── 1+2 · one pipe all the way: round, square and hexagonal arrive; the round pipe stays,
#            and the fittings go onto it: a tee, an elbow and riser, a flange pair, then the nut-bolts ──
def pipes_and_fittings():
    P = 0.42                                   # the pipe phase is the first 42% of the scroll
    F = lambda a: round(P + a * (1 - P), 3)    # fittings phase times, from 0..1 into the rest
    s = Scene('pipe', 600, [('pipe', [0.06, 0.16, 0.26], 0, P), ('fittings', [F(.12), F(.32), F(.56), F(.84)], P, 1)])
    run = pipe_x(Part(), -520, 330, open0=True, open1=True)
    s.add(run, 0.02, 0.1, (-1500, 0, 0))
    lbl = Part(); lbl.label((-560, -70, 0), 'Round', 'end')
    s.add(lbl, 0.02, 0.1, (-1500, 0, 0), out=(0.33, 0.06, (0, 0, 0)))
    for i, (name, outer, inner) in enumerate([('Square', rect(88, 88), rect(74, 74)), ('Hexagonal', hexagon(52), hexagon(44))]):
        y = -210 - i * 210
        p = Part().extrude([outer, inner], (-520, y, 0), Z, Y, X, 850)
        p.label((-560, y - 75, 0), name, 'end')
        s.add(p, round(0.12 + i * 0.1, 2), 0.1, (-1500, 0, 0), out=(0.33, 0.08, (1700, 0, 0)))

    # tee: a sleeve round the pipe and a branch that sits on it in a proper saddle
    tee = Part()
    tee.extrude([circle(55)], (-62, 0, 0), Z, Y, X, 124, caps=(False, False))
    for x, nn in ((-62, NX), (62, X)):              # rims only: the pipe shows through the middle
        tee.face([[(x, v, u) for u, v in circle(55)], [(x, v, u) for u, v in circle(R_OUT)][::-1]], nn)
    rb, top, n = 52, 190, 36
    for j in range(n):
        f0, f1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
        q = lambda f, yy: (rb * math.cos(f), yy, rb * math.sin(f))
        y0 = lambda f: math.sqrt(max(0.0, 55 ** 2 - (rb * math.sin(f)) ** 2))
        fm = (f0 + f1) / 2
        tee.face([[q(f0, y0(f0)), q(f1, y0(f1)), q(f1, top), q(f0, top)]], (math.cos(fm), 0, math.sin(fm)))
    tee.face([[(rb * math.cos(f), top, rb * math.sin(f)) for f in [2 * math.pi * k / 40 for k in range(40)]],
              [(R_IN * math.cos(f), top, R_IN * math.sin(f)) for f in [2 * math.pi * k / 40 for k in range(40)]][::-1]], Y)
    tee.face([[(R_IN * math.cos(f), top, R_IN * math.sin(f)) for f in [2 * math.pi * k / 40 for k in range(40)]]], Y, cls='h')
    tee.label((0, 250, 0), 'Tee', 'middle')
    s.add(tee, F(0.04), F(0.16) - F(0), (0, 700, 0))

    # elbow and riser: the same pipe size, so the bend runs on smoothly from the pipe
    elbow = Part().elbow((330, 110, 0), NY, X, 110, R_OUT, None, 0, math.pi / 2, seg=24, ring=32)
    pipe_y(elbow, 110, 380, x=440)
    elbow.label((300, 210, 0), 'Elbow', 'end')
    s.add(elbow, F(0.24), F(0.16) - F(0), (900, 0, 0))

    # flange pair: one welded on our pipe, the other on the next length coming in
    fl_a = Part()
    fl_a.extrude([circle(104)], (-520, 0, 0), Z, Y, NX, 24)
    fl_a.extrude([circle(60)], (-520, 0, 0), Z, Y, X, 60, caps=(False, False))
    s.add(fl_a, F(0.42), F(0.12) - F(0), (-700, 0, 0))
    fl_b = Part()
    fl_b.extrude([circle(60)], (-572, 0, 0), Z, Y, NX, 56, caps=(False, False))
    fl_b.extrude([circle(104)], (-548, 0, 0), Z, Y, NX, 24)
    pipe_x(fl_b, -860, -628, open0=True)
    fl_b.label((-560, 150, 0), 'Flange', 'middle')
    s.add(fl_b, F(0.5), F(0.14) - F(0), (-900, 0, 0))

    # nut-bolts: studs go through both flanges, nuts run down and tighten against the face
    bolts, nuts = Part(), Part()
    for k in range(8):
        t = 2 * math.pi * k / 8 + math.pi / 8
        y, z = 80 * math.cos(t), 80 * math.sin(t)
        bolts.extrude([circle(8, 14)], (-604, y, z), Z, Y, X, 60, caps=(True, False))
        hex_nut(nuts, -592, -572, y, z)
    s.add(bolts, F(0.64), F(0.12) - F(0), (-160, 0, 0))
    nuts.label((-600, -150, 0), 'Nut-Bolt', 'middle')
    s.add(nuts, F(0.78), F(0.14) - F(0), (-200, 0, 0))
    return s


# ── 3 · angles & channels: four sections, then they become a pipe support ──
def angles():
    s = Scene('angles', 340)
    L = 620
    members = [
        ('Equal Angle', angle_profile(80, 80, 10)),
        ('Unequal Angle', angle_profile(110, 65, 10)),
        ('L-Angle', angle_profile(130, 130, 13)),
        ('Channel', channel_profile(130, 60, 10)),
    ]
    for i, (name, prof) in enumerate(members):
        y = 480 - i * 205
        p = Part().extrude([prof], (0, y, -40), Z, Y, X, L)
        p.label((-30, y - 40, 0), name, 'end')
        s.add(p, round(0.04 + i * 0.13, 2), 0.12, (-1500, 0, 0), out=(0.6, 0.1, (1600, 0, 0)))
    # then the same sections at work: a pipe rack. Each piece is named as it goes in
    posts = Part()
    for x in (-230, 190):
        posts.extrude([angle_profile(70, 70, 9)], (x, -80, -35), X, Z, Y, 420)
    posts.label((-300, 60, 60), 'Angle posts', 'end')
    s.add(posts, 0.68, 0.08, (0, -700, 0))
    brace = Part().extrude([angle_profile(60, 45, 8)], (-230, 80, -30), Z, Y, X, 490)
    brace.label((330, 110, -20), 'Angle brace', 'start')
    s.add(brace, 0.75, 0.08, (900, 0, 0))
    beam = Part().extrude([channel_profile(110, 55, 9)], (-280, 340, -30), Z, Y, X, 600)
    beam.label((-330, 440, 40), 'Channel beam', 'end')
    s.add(beam, 0.82, 0.08, (0, 600, 0))
    pipe = pipe_x(Part(), -220, 220, open1=True)
    pipe.faces = [([[(pt[2], pt[1] + 500, pt[0]) for pt in loop] for loop in loops], (nn[2], nn[1], nn[0]), c) for loops, nn, c in pipe.faces]
    pipe.label((60, 640, 0), 'Pipe line on top', 'start')
    s.add(pipe, 0.89, 0.08, (900, 0, 0))
    s.phases = [('angles', [0.08, 0.21, 0.34, 0.47], 0, 1)]
    return s


# ── 4 · sheets & plates: six items drop onto the floor one by one ──
def sheets():
    s = Scene('sheets', 340)
    # two columns, three rows, laid out on the screen and mapped back onto the floor
    spots = [floor_at(sx, sy) for sy in (-230, 20, 270) for sx in (-260, 300)]
    items = []
    # sheet
    p = Part().extrude([rect(340, 230)], (0, 0, 0), X, Z, Y, 6)
    items.append(('Sheet', p))
    # coil, lying on its side, with wraps marked on the face
    p = Part().extrude([circle(110, 48), circle(46, 32)], (-70, 110, 0), Z, Y, X, 150)
    for r in (64, 82, 98):
        p.face([[(-70.6, 110 + r * math.sin(a), r * math.cos(a)) for a in [2 * math.pi * i / 48 for i in range(48)]],
                [(-70.6, 110 + (r - 2.5) * math.sin(a), (r - 2.5) * math.cos(a)) for a in [2 * math.pi * i / 48 for i in range(48)]][::-1]],
               NX, cls=1)
    items.append(('Coil', p))
    # patta: three wide flat strips
    p = Part()
    for k in range(3):
        p.extrude([rect(400, 80, 0, (k - 1) * 92)], (0, 0, 0), X, Z, Y, 7)
    items.append(('Patta', p))
    # patti: five narrow strips
    p = Part()
    for k in range(5):
        p.extrude([rect(400, 34, 0, (k - 2) * 44)], (0, 0, 0), X, Z, Y, 5)
    items.append(('Patti', p))
    # chequered plate: a plate with raised diamond lugs
    p = Part().extrude([rect(340, 230)], (0, 0, 0), X, Z, Y, 7)
    for i in range(10):
        for j in range(6):
            cx, cz = -150 + i * 33, -90 + j * 36
            ang = math.pi / 4 if (i + j) % 2 else -math.pi / 4
            u, v = (math.cos(ang), 0, math.sin(ang)), (-math.sin(ang), 0, math.cos(ang))
            p.extrude([rect(24, 6)], (cx, 7, cz), u, v, Y, 3)
    items.append(('Chequered Plate', p))
    # perforated sheet: a plate with a grid of holes
    p = Part().extrude([rect(340, 230)], (0, 0, 0), X, Z, Y, 6)
    for i in range(11):
        for j in range(7):
            cx, cz = -150 + i * 30, -96 + j * 32
            p.face([[(cx + 9 * math.cos(a), 6.4, cz + 9 * math.sin(a)) for a in [2 * math.pi * k / 14 for k in range(14)]]], Y, cls='h')
    items.append(('Perforated Sheet', p))
    for i, ((name, p), spot) in enumerate(zip(items, spots)):
        p.faces = [([[add(pt, spot) for pt in loop] for loop in loops], n, c) for loops, n, c in p.faces]
        sx, sy = (-260, 300)[i % 2], (-230, 20, 270)[i // 2]
        p.label(floor_at(sx - 175, sy + 112), name, 'start')
        s.add(p, round(0.04 + i * 0.14, 2), 0.12, (0, 800, 0))
    s.phases = [('sheets', [0.1, 0.24, 0.38, 0.52, 0.66, 0.8], 0, 1)]
    return s


# ── 5 · bars: round, square, flat, hexagonal ──
def bars():
    s = Scene('bars', 240)
    L = 700
    for i, (name, prof) in enumerate([
        ('Round', circle(30)),
        ('Square', rect(58, 58)),
        ('Flat', rect(22, 110)),
        ('Hexagonal', hexagon(36)),
    ]):
        y = 400 - i * 140
        p = Part().extrude([prof], (0, y, 0), Z, Y, X, L)
        p.label((-30, y - 55, 0), name, 'end')
        s.add(p, round(0.06 + i * 0.18, 2), 0.16, (-1500, 0, 0))
    s.phases = [('bars', [0.12, 0.3, 0.48, 0.66], 0, 1)]
    return s


SCENES = [pipes_and_fittings, angles, sheets, bars]


def routes():
    """Pan-India: routes come in from every edge and meet at 'your site'. Each draws itself as you scroll."""
    rnd = random.Random(7)
    W, H, cx, cy = 1000, 620, 500, 330
    out = []
    for k in range(16):
        t = 2 * math.pi * k / 16 + rnd.uniform(-0.12, 0.12)
        sx, sy = cx + 560 * math.cos(t), cy + 380 * math.sin(t)
        mx, my = (sx + cx) / 2 + rnd.uniform(-90, 90), (sy + cy) / 2 + rnd.uniform(-70, 70)
        a = round(0.04 + (k % 8) * 0.045, 3)
        out.append(f'<path class="route" d="M{sx:.0f} {sy:.0f}Q{mx:.0f} {my:.0f} {cx} {cy}" pathLength="1" data-draw data-a="{a}" data-w="0.38"/>')
        out.append(f'<circle class="route__dot" cx="{sx:.0f}" cy="{sy:.0f}" r="4"/>')
    return (f'<svg class="routes" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{"".join(out)}'
            f'<g class="route__site"><circle cx="{cx}" cy="{cy}" r="44"/><circle cx="{cx}" cy="{cy}" r="10"/></g></svg>')
