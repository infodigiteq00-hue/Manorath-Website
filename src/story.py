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


def tube_x(p, x0, x1, y=0, z=0, ro=R_OUT, ri=R_IN):
    return p.extrude([circle(ro), circle(ri)], (x0, y, z), Z, Y, X, x1 - x0)


def tube_y(p, y0, y1, x=0, z=0, ro=R_OUT, ri=R_IN):
    return p.extrude([circle(ro), circle(ri)], (x, y0, z), X, Z, Y, y1 - y0)


def hex_nut(p, x0, x1, y, z, r=15):
    return p.extrude([hexagon(r)], (x0, y, z), Z, Y, X, x1 - x0)


class Scene:
    def __init__(self, key, height):
        self.key, self.height, self.parts = key, height, []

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


# ── 1 · pipes: round, square, hexagonal slide in one after another ──
def pipes():
    s = Scene('pipe', 260)
    L = 700
    for i, (name, outer, inner) in enumerate([
        ('Round', circle(48), circle(40)),
        ('Square', rect(88, 88), rect(74, 74)),
        ('Hexagonal', hexagon(52), hexagon(44)),
    ]):
        y = 360 - i * 180
        p = Part().extrude([outer, inner], (0, y, 0), Z, Y, X, L)
        p.label((-30, y - 75, 0), name, 'end')
        s.add(p, round(0.06 + i * 0.24, 2), 0.2, (-1500, 0, 0))
    return s, [0.12, 0.36, 0.6]


# ── 2 · fittings: a tee drops in, an elbow and riser join, flanges meet, bolts go in, nuts tighten ──
def fittings():
    s = Scene('fittings', 340)
    run = Part()
    tube_x(run, -520, -62)
    tube_x(run, 62, 330)
    s.add(run, -1, 1, (0, 0, 0))
    tee = Part()
    tube_x(tee, -62, 62, ro=55)
    tube_y(tee, 50, 190, ro=55)
    tee.label((0, 260, 0), 'Tee', 'middle')
    s.add(tee, 0.06, 0.16, (0, 700, 0))
    elbow = Part().elbow((330, 110, 0), NY, X, 110, 55, R_IN, 0, math.pi / 2)
    tube_y(elbow, 110, 380, x=440)
    elbow.label((300, 200, 0), 'Elbow', 'end')
    s.add(elbow, 0.26, 0.16, (900, 0, 0))
    fl_a = Part()
    fl_a.extrude([circle(104), circle(R_IN)], (-520, 0, 0), Z, Y, NX, 24)
    fl_a.extrude([circle(58), circle(R_IN)], (-520, 0, 0), Z, Y, X, 60)
    s.add(fl_a, 0.44, 0.12, (-700, 0, 0))
    fl_b = Part()
    fl_b.extrude([circle(104), circle(R_IN)], (-548, 0, 0), Z, Y, NX, 24)
    fl_b.extrude([circle(58), circle(R_IN)], (-572, 0, 0), Z, Y, NX, 56)
    tube_x(fl_b, -860, -628)
    fl_b.label((-560, 150, 0), 'Flange', 'middle')
    s.add(fl_b, 0.52, 0.14, (-900, 0, 0))
    # only the bolt ends in front of the near flange are drawn; the rest is hidden inside it anyway
    bolts, nuts = Part(), Part()
    for k in range(8):
        t = 2 * math.pi * k / 8 + math.pi / 8
        y, z = 80 * math.cos(t), 80 * math.sin(t)
        bolts.extrude([circle(8, 12)], (-614, y, z), Z, Y, X, 42)
        hex_nut(nuts, -586, -572, y, z)
    s.add(bolts, 0.66, 0.12, (-140, 0, 0))
    nuts.label((-600, -140, 0), 'Nut-Bolt', 'middle')
    s.add(nuts, 0.78, 0.16, (-260, 0, 0))
    return s, [0.12, 0.32, 0.56, 0.84]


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
    # used together: angle posts, a channel beam, an angle brace, and a pipe resting on top
    posts = Part()
    for x in (-230, 190):
        posts.extrude([angle_profile(70, 70, 9)], (x, -80, -35), X, Z, Y, 420)
    s.add(posts, 0.7, 0.1, (0, -700, 0))
    beam = Part().extrude([channel_profile(110, 55, 9)], (-280, 340, -30), Z, Y, X, 600)
    beam.extrude([angle_profile(60, 45, 8)], (-230, 80, -30), Z, Y, X, 490)
    s.add(beam, 0.78, 0.1, (0, 600, 0))
    pipe = Part().extrude([circle(48), circle(40)], (0, 500, -220), X, Y, Z, 440)
    pipe.label((-300, -190, 60), 'Used together: a pipe support', 'start')
    s.add(pipe, 0.88, 0.1, (900, 0, 0))
    return s, [0.08, 0.21, 0.34, 0.47]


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
    return s, [0.1, 0.24, 0.38, 0.52, 0.66, 0.8]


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
    return s, [0.12, 0.3, 0.48, 0.66]


SCENES = [pipes, fittings, angles, sheets, bars]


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
