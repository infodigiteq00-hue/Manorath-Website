"""The product story: five scroll scenes drawn with iso.py, plus the pan-India routes.

Each part enters over a slice of its scene's scroll progress: `a` (start) and `w`
(width), coming from `move` (a world-space vector). Parts with `out` leave again
over (oa, ow) toward `away`. js/story.js sets every part's position from the
scroll position, so scrolling back up takes the assembly apart again.
"""
import html, math, random
from iso import Part, render, offset, floor_at, add, norm as norm3, cross as cross3, circle, rect, hexagon, angle_profile, channel_profile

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
#            and the fittings go onto it: a tee, an elbow and riser, a flange pair, then the nut-bolts.
# Parts are separate layers, stacked far to near (the camera looks from the -x side), so nothing
# nearer is ever painted over by something behind it.
def pipes_and_fittings():
    P = 0.42                                   # the pipe phase is the first 42% of the scroll
    F = lambda a: round(P + a * (1 - P), 3)    # fittings phase times, from 0..1 into the rest
    W = lambda w: round(w * (1 - P), 3)
    s = Scene('pipe', 600, [('pipe', [0.06, 0.16, 0.26], 0, P), ('fittings', [F(.12), F(.32), F(.56), F(.84)], P, 1)])
    IN = (-1500, 0, 0)

    # the pipe, cut where fittings will join so each piece can sit in the right layer
    elbow = Part().elbow((330, 110, 0), NY, X, 110, R_OUT, None, 0, math.pi / 2, seg=24, ring=32)
    pipe_y(elbow, 110, 380, x=440)
    elbow.label((300, 210, 0), 'Elbow', 'end')
    right = pipe_x(Part(), 62, 330, open1=True)
    mid = pipe_x(Part(), -62, 62)
    left = pipe_x(Part(), -520, -62, open0=True)

    # tee: a sleeve over the pipe, and the branch seated on it in a saddle
    tee = Part()
    rs, rb, top = 54, 48, 200
    tee.extrude([circle(rs, 48)], (-64, 0, 0), Z, Y, X, 128, caps=(False, False), step=8)
    for x, nn in ((-64, NX), (64, X)):
        tee.face([[(x, v, u) for u, v in circle(rs, 48)], [(x, v, u) for u, v in circle(R_OUT, 48)][::-1]], nn)
    n = 48
    for j in range(n):
        f0, f1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
        base = lambda f: math.sqrt(max(0.0, rs ** 2 - (rb * math.sin(f)) ** 2))
        for k in range(8):                       # in short rings, so the branch sorts cleanly against the sleeve
            ya = lambda f: base(f) + (top - base(f)) * k / 8
            yb = lambda f: base(f) + (top - base(f)) * (k + 1) / 8
            q = lambda f, yy: (rb * math.cos(f), yy, rb * math.sin(f))
            fm = (f0 + f1) / 2
            tee.face([[q(f0, ya(f0)), q(f1, ya(f1)), q(f1, yb(f1)), q(f0, yb(f0))]], (math.cos(fm), 0, math.sin(fm)))
    ring = [2 * math.pi * k / 48 for k in range(48)]
    tee.face([[(rb * math.cos(f), top, rb * math.sin(f)) for f in ring], [(R_IN * math.cos(f), top, R_IN * math.sin(f)) for f in ring][::-1]], Y)
    tee.face([[(R_IN * math.cos(f), top, R_IN * math.sin(f)) for f in ring]], Y, cls='h')
    tee.label((0, 262, 0), 'Tee', 'middle')

    # flange pair: one welded on our pipe, the other on the next length coming in
    fl_a = Part()
    fl_a.extrude([circle(60, 48)], (-460, 0, 0), Z, Y, NX, 60, caps=(False, False))
    fl_a.extrude([circle(104, 56)], (-520, 0, 0), Z, Y, NX, 24, caps=(False, True))
    fl_b = Part()
    fl_b.extrude([circle(104, 56)], (-548, 0, 0), Z, Y, NX, 24, caps=(False, True))
    fl_b.extrude([circle(60, 48)], (-572, 0, 0), Z, Y, NX, 56, caps=(False, False))
    pipe_x(fl_b, -860, -628, open0=True)
    fl_b.label((-560, 150, 0), 'Flange', 'middle')

    # nut-bolts: only what stands proud of the near flange face is drawn; the rest is inside the flanges
    bolts, nuts = Part(), Part()
    for k in range(8):
        t = 2 * math.pi * k / 8 + math.pi / 8
        y, z = 80 * math.cos(t), 80 * math.sin(t)
        bolts.extrude([circle(8, 14)], (-608, y, z), Z, Y, X, 36, caps=(True, False))
        hex_nut(nuts, -594, -572, y, z)
    nuts.label((-600, -150, 0), 'Nut-Bolt', 'middle')

    # far to near
    s.add(elbow, F(0.24), W(0.16), (900, 0, 0))
    s.add(right, 0.02, 0.1, IN)
    s.add(mid, 0.02, 0.1, IN)
    s.add(tee, F(0.04), W(0.16), (0, 700, 0))
    s.add(left, 0.02, 0.1, IN)
    lbl = Part(); lbl.label((-560, -70, 0), 'Round', 'end')
    s.add(lbl, 0.02, 0.1, IN, out=(0.33, 0.06, (0, 0, 0)))
    for i, (name, outer, inner) in enumerate([('Square', rect(88, 88), rect(74, 74)), ('Hexagonal', hexagon(52), hexagon(44))]):
        y = -210 - i * 210
        p = Part().extrude([outer, inner], (-520, y, 0), Z, Y, X, 850)
        p.label((-560, y - 75, 0), name, 'end')
        s.add(p, round(0.12 + i * 0.1, 2), 0.1, IN, out=(0.33, 0.08, (1700, 0, 0)))
    s.add(fl_a, F(0.42), W(0.12), (-700, 0, 0))
    s.add(fl_b, F(0.5), W(0.14), (-900, 0, 0))
    s.add(bolts, F(0.64), W(0.12), (-160, 0, 0))
    s.add(nuts, F(0.78), W(0.14), (-200, 0, 0))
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
    # then where they go: a pipe rack, built only from the four sections in the list, each labelled
    # with exactly its product name. Channel frames, unequal-angle ties, equal-angle braces,
    # L-angle clips holding the pipes. Layers are stacked far to near.
    def frame(z):
        f = Part()
        for x in (-280, 220):                                     # channel columns
            f.extrude([channel_profile(120, 60, 9)], (x, 0, z), X, Z, Y, 400)
        f.extrude([channel_profile(110, 55, 9)], (-300, 400, z), Z, Y, X, 600)   # channel beam
        return f
    far, near = frame(-190), frame(150)
    ties = Part()                                                 # unequal angles tie the two frames together
    for x in (-250, 250):
        ties.extrude([angle_profile(55, 40, 6)], (x, 210, -190), X, Y, Z, 400)
    braces = Part()                                               # equal angles brace each corner
    for z in (-190, 150):
        for x0, sgn in ((-220, 1), (220, -1)):
            d = norm3((sgn * 110, 110, 0))
            braces.extrude([angle_profile(36, 36, 5)], (x0, 290, z + 20), Z, cross3(d, Z), d, 155)
    clips = Part()                                                # L-angles on the beams keep each pipe in line
    for z in (-160, 180):
        for x in (-218, -88, 32, 178):
            clips.extrude([angle_profile(30, 34, 5)], (x, 510, z), X, Y, Z, 40)
    pipes = Part()
    for x, r in ((-170, 40), (-40, 40), (100, 52)):
        line = pipe_x(Part(), -260, 260, ro=r, ri=r - 7, open1=True)
        for loops, nn, c in line.faces:                           # turn it to run across the beams, along z
            pipes.face([[(x + q[2], 510 + r + q[1], q[0] - 20) for q in loop] for loop in loops], (nn[2], nn[1], nn[0]), c)
    near.label((-420, 120, 160), 'Channel', 'end', target=(-250, 180, 270))
    ties.label((420, 120, 260), 'Unequal Angle', 'start', target=(277, 236, 60))
    braces.label((420, 330, 170), 'Equal Angle', 'start', target=(165, 345, 190))
    clips.label((420, 560, 160), 'L-Angle', 'start', target=(193, 526, 200))
    pipes.label((-330, 700, -60), 'Pipes', 'end', target=(-170, 592, -40))
    s.add(far, 0.64, 0.07, (0, -800, 0))
    s.add(ties, 0.72, 0.07, (0, 0, -900))
    s.add(braces, 0.79, 0.06, (0, 700, 0))
    s.add(near, 0.64, 0.07, (0, -800, 0))
    s.add(clips, 0.85, 0.06, (0, 600, 0))
    s.add(pipes, 0.91, 0.07, (0, 0, 1200))
    s.phases = [('angles', [0.08, 0.21, 0.34, 0.47], 0, 0.62),
                ('angles', [0.79, 0.72, 0.85, 0.64], 0.62, 1, 'Where they go: a pipe rack. Each section is named where it sits.')]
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


# India, traced by hand as (lon, lat), clockwise from Kutch, with J&K and Ladakh as on the official Indian map
INDIA = [(68.2,23.6),(68.8,24.3),(70.0,24.2),(70.6,24.4),(71.0,24.45),(70.7,25.7),(70.2,26.5),(69.5,27.0),(70.4,28.0),(71.9,27.9),
         (72.9,29.0),(73.4,29.95),(74.6,31.0),(74.5,31.7),(75.3,32.3),(74.6,32.8),(73.9,32.9),(73.6,33.2),(73.6,34.2),(73.4,34.8),
         (73.9,35.1),(72.7,35.7),(72.5,36.2),(73.2,36.7),(74.0,36.85),(74.7,37.05),(75.4,36.95),(76.1,36.6),(77.0,36.0),(77.9,35.5),
         (78.6,35.7),(79.6,35.85),(80.3,35.5),(80.2,34.7),(79.6,34.4),(78.9,33.6),(79.3,32.7),(78.5,32.4),(78.7,31.5),(79.3,31.1),
         (80.2,30.6),(81.0,30.2),(80.4,29.7),(80.1,28.9),(81.1,28.4),(83.3,27.4),(85.2,26.8),(86.0,26.6),(87.2,26.4),(88.1,26.45),
         (88.1,27.9),(88.8,28.0),(88.9,27.3),(89.7,26.75),(91.9,26.85),(92.1,27.3),(91.6,27.8),(92.6,28.0),(93.5,28.7),(94.6,29.3),
         (96.1,29.4),(96.5,28.9),(97.3,28.3),(96.9,27.7),(97.0,27.2),(96.0,26.6),(95.1,26.0),(94.6,25.1),(94.2,23.9),(93.3,24.0),
         (93.3,23.0),(92.9,22.0),(92.5,22.9),(92.2,23.7),(91.9,23.4),(91.6,22.95),(91.2,23.6),(91.2,24.1),(92.1,24.4),(92.4,24.95),
         (91.0,25.2),(89.85,25.3),(89.8,26.0),(89.0,26.25),(88.5,26.3),(88.1,25.8),(89.0,25.25),(88.1,24.9),(88.1,24.5),(88.75,24.2),
         (88.6,23.6),(88.9,23.0),(89.05,21.9),(88.1,21.7),(87.1,21.5),(86.9,20.8),(86.4,20.0),(85.2,19.5),(84.1,18.3),(82.4,16.8),
         (82.2,16.5),(81.2,16.0),(80.7,15.7),(80.1,15.6),(80.1,14.0),(80.3,13.2),(79.9,12.0),(79.8,10.4),(78.9,9.6),(78.2,8.8),
         (77.55,8.1),(76.6,8.9),(76.2,10.0),(75.7,11.4),(74.8,12.9),(74.1,14.8),(73.4,16.0),(72.9,18.8),(72.8,20.0),(72.7,21.0),
         (72.6,22.2),(72.2,21.9),(72.1,21.2),(71.0,20.75),(70.2,21.0),(69.0,22.25),(70.2,22.55),(70.4,22.95),(69.5,22.8),(68.6,23.2)]
ISLES = [[(92.8,13.5),(93.05,13.2),(92.95,12.2),(92.7,11.6),(92.6,12.3)], [(92.45,10.85),(92.6,10.7),(92.5,10.5),(92.35,10.7)],
         [(93.7,7.35),(93.95,7.1),(93.9,6.8),(93.7,7.0)], [(92.75,9.25),(92.85,9.15),(92.8,9.05)], [(72.6,11.1),(72.7,10.95),(72.6,10.85)],
         [(73.0,8.35),(73.1,8.28),(73.0,8.2)], [(72.15,11.7),(72.25,11.6),(72.15,11.5)]]


HOME = ('Ankleshwar', 73.0, 21.63)
# Where the goods go: name, lon, lat, which goods, label side. Nearest first; the cities only show the spread across India.
DROPS = [('Mumbai', 72.88, 19.07, 1, 'end'), ('Hyderabad', 78.48, 17.4, 0, 'start'), ('Raipur', 81.6, 21.25, 2, 'start'), ('Delhi', 77.2, 28.6, 3, 'start'),
         ('Kochi', 76.4, 10.0, 2, 'end'), ('Chennai', 80.2, 13.1, 1, 'start'), ('Jammu', 74.9, 32.7, 0, 'end'), ('Kolkata', 88.3, 22.6, 3, 'start'), ('Guwahati', 91.7, 26.1, 0, 'middle')]


def goods():
    """Four small loads: a bundle of pipe, a coil, I-beams, a stack of sheet. Each centred on its foot, about 60 units wide."""
    pipe, coil, beam, sheet = Part(), Part(), Part(), Part()
    for x, y in ((-62, 60), (62, 60), (0, 167)):
        pipe.extrude([[(u + x, v + y) for u, v in circle(60, 24)], [(u + x, v + y) for u, v in circle(44, 24)]], (0, 0, -190), X, Y, Z, 380)
    coil.extrude([circle(135, 48), circle(62, 32)], (0, 135, -85), X, Y, Z, 170)
    w, h, t = 130, 170, 26
    for cx in (-80, 80):
        beam.extrude([[(cx + u, v) for u, v in [(-w/2, 0), (w/2, 0), (w/2, t), (t/2, t), (t/2, h - t), (w/2, h - t), (w/2, h), (-w/2, h), (-w/2, h - t), (-t/2, h - t), (-t/2, t), (-w/2, t)]]],
                     (0, 0, -190), X, Y, Z, 380)
    for i in range(4):
        sheet.extrude([rect(300, 22, 0, i * 32 + 11)], (0, 0, -180), X, Y, Z, 360)
    out = ''
    for i, part in enumerate((pipe, coil, beam, sheet)):
        svg, (x0, y0, x1, y1) = render(part)
        k = 58 / max(x1 - x0, y1 - y0)
        out += f'<g id="in-g{i}" transform="scale({k:.4f}) translate({-(x0 + x1) / 2:.1f} {-y1:.1f})">{svg}</g>'
    return out


def india(style):
    """India cut from one thick steel plate. As you scroll, loads of metal leave Ankleshwar and settle across the country."""
    rnd = random.Random(3)
    k = 22
    def rough(pts, rounds, amp):                                        # small breaks between the traced points, like a real coast
        for _ in range(rounds):
            out = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                d = rnd.uniform(-amp, amp)
                out += [(x0, y0), ((x0 + x1) / 2 - (y1 - y0) * d, (y0 + y1) / 2 + (x1 - x0) * d)]
            pts = out
        return pts
    def at(lon, lat):
        x, y = (lon - 82) * math.cos(math.radians(22)) * k, -(lat - 22) * k
        return x + y * 0.10, y * 0.94                                   # leaned back a little
    def path(pts):
        return 'M' + 'L'.join('%.1f %.1f' % at(*q) for q in pts) + 'Z'
    d = path(rough(INDIA, 2, 0.11))
    isles = ''.join(path(i) for i in ISLES)
    edge = ''.join(f'<use href="#in-main" y="{y}"/>' for y in range(18, 0, -2)) + '<use href="#in-isles" y="4"/>'
    hx, hy = at(*HOME[1:])
    lines, loads = '', []
    for i, (name, lon, lat, g, side) in enumerate(DROPS):
        x, y = at(lon, lat)
        far = math.hypot(x - hx, y - hy)
        cx, cy = (hx + x) / 2, (hy + y) / 2 - far * 0.22                # the route rises a little, like a throw
        a, w = round(0.03 + i * 0.065, 3), 0.36
        lines += f'<path class="india__route" pathLength="1" d="M{hx:.1f} {hy:.1f}Q{cx:.1f} {cy:.1f} {x:.1f} {y:.1f}" data-draw data-a="{a}" data-w="{w}"/>'
        tx, ty = {'start': (x + 36, y - 8), 'end': (x - 36, y - 8), 'middle': (x, y + 20)}[side]
        loads.append((y, f'<g data-route="{hx:.1f} {hy:.1f} {cx:.1f} {cy:.1f} {x:.1f} {y:.1f}" data-a="{a}" data-w="{w}" transform="translate({x:.1f} {y:.1f})"><use href="#in-g{g}" y="6"/></g>'
                         f'<text class="india__city" x="{tx:.1f}" y="{ty:.1f}" text-anchor="{side}" data-a="{a + w - 0.08:.3f}" data-w="0.1">{name}</text>'))
    loads = ''.join(m for _, m in sorted(loads))                        # south in front of north
    return (f'<svg class="india" style="{style}" viewBox="-345 -350 690 740" aria-hidden="true"><defs><path id="in-main" d="{d}"/><path id="in-isles" d="{isles}"/><g id="in-shape"><use href="#in-main"/><use href="#in-isles"/></g>{goods()}'
            f'<radialGradient id="in-lit" gradientUnits="userSpaceOnUse" cx="{hx:.0f}" cy="{hy:.0f}" r="480"><stop offset="0" stop-color="#5d6670"/><stop offset=".45" stop-color="#3d444d"/><stop offset="1" stop-color="#282d34"/></radialGradient>'
            '<pattern id="in-brush" width="240" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-16)"><path d="M0 1H240M30 3.5H210M0 5.5H150" stroke="#fff" stroke-opacity=".06" stroke-width=".8"/><path d="M0 2.4H180M70 4.6H240" stroke="#000" stroke-opacity=".08" stroke-width=".8"/></pattern></defs>'
            f'<g class="india__edge">{edge}</g><use href="#in-shape" fill="url(#in-lit)"/><use href="#in-shape" fill="url(#in-brush)"/><use href="#in-shape" class="india__rim"/>'
            f'{lines}{loads}'
            f'<circle class="india__home" cx="{hx:.1f}" cy="{hy:.1f}" r="8"/><text class="india__from" x="{hx - 18:.1f}" y="{hy + 4:.1f}" text-anchor="end">{HOME[0]}</text></svg>')


def metal_sample():
    """What the metal-choice cards show: three pipes stacked, a beam and a square tube beside them. Takes the colours of its card."""
    P = Part()
    L = 330
    for x, y in ((-62, 60), (62, 60), (0, 167)):
        P.extrude([[(u + x, v + y) for u, v in circle(60, 56)], [(u + x, v + y) for u, v in circle(47, 56)]], (0, 0, -L / 2), X, Y, Z, L)
    beam = Part()
    w, h, t = 110, 150, 14
    beam.extrude([[(-w/2, 0), (w/2, 0), (w/2, t), (t/2, t), (t/2, h - t), (w/2, h - t), (w/2, h), (-w/2, h), (-w/2, h - t), (-t/2, h - t), (-t/2, t), (-w/2, t)]],
                 (205, 0, -L / 2), X, Y, Z, L)
    return _svg([(P, 's'), (beam, 's')])


def metal_more(styles):
    """The third card: a round bar in each of the other metals."""
    out, boxes = [], []
    for i, st in enumerate(styles):
        svg, box = render(Part().extrude([circle(46, 56)], (-110 + i * 110, 46, -165), X, Y, Z, 330))
        out.append(f'<g style="{st}">{svg}</g>'); boxes.append(box)
    x0, y0, x1, y1 = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)
    return f'<svg viewBox="{x0 - 20:.0f} {y0 - 20:.0f} {x1 - x0 + 40:.0f} {y1 - y0 + 40:.0f}" aria-hidden="true">{"".join(out)}</svg>'


def revolve(p, cx, cz, prof, n=72):
    """A surface of revolution round a vertical axis at (cx, cz). prof: (radius, height) points, bottom to top."""
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        dr, dy = r1 - r0, y1 - y0
        L = math.hypot(dr, dy) or 1
        nr, ny = dy / L, -dr / L                                    # outward normal in the profile plane
        for j in range(n):
            f0, f1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            fm = (f0 + f1) / 2
            q = lambda r, y, f: (cx + r * math.cos(f), y, cz + r * math.sin(f))
            p.face([[q(r0, y0, f0), q(r0, y0, f1), q(r1, y1, f1), q(r1, y1, f0)]], (nr * math.cos(fm), ny, nr * math.sin(fm)))
    return p


def _wall(r, y0, y1, step=40):
    k = max(1, round((y1 - y0) / step))
    return [(r, y0 + (y1 - y0) * i / k) for i in range(k + 1)]


def plant():
    """A small plant built from what Manorath supplies: two storage tanks on plinths, an I-beam pipe rack,
    and three pipes on the rack running from tank to tank, flanged at the nozzles. One part, so every
    small face sorts against every other and nothing shows through."""
    P = Part()
    # tank A: plinth, shell, domed roof, roof nozzle
    ax, az, ar, ah = -440, -10, 124, 330
    dome = [(ar * math.cos(t), ah + 64 * math.sin(t)) for t in [i * math.pi / 2 / 8 for i in range(1, 9)]]
    base = Part()                                                       # concrete plinths
    revolve(base, ax, az, [(142, 0), (142, 18), (0, 18)])
    revolve(P, ax, az, _wall(ar, 18, ah) + dome)
    revolve(P, ax, az, [(22, ah + 58), (22, ah + 84), (30, ah + 84), (30, ah + 92), (0, ah + 92)], n=32)
    # tank B: plinth, shell, cone roof
    bx, bz, br, bh = 450, -30, 104, 280
    revolve(base, bx, bz, [(120, 0), (120, 16), (0, 16)])
    revolve(P, bx, bz, _wall(br, 16, bh) + [(br * 0.5, bh + 34), (0, bh + 46)])
    # caged ladder up tank A, on the side facing the camera
    f = math.radians(112)
    ux, uz = math.cos(f), math.sin(f)                                    # out from the tank
    tx, tz = -uz, ux                                                     # along the shell
    def box(c, a, b, h, y0, y1):
        cx_, cz_ = ax + c[0], az + c[1]
        pts = [(cx_ + sx * a * tx + sz * b * ux, cz_ + sx * a * tz + sz * b * uz) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        P.extrude([pts], (0, y0, 0), X, Z, Y, y1 - y0, step=30)
    R0 = ar + 14
    for side in (-1, 1):
        box((R0 * ux + side * 13 * tx, R0 * uz + side * 13 * tz), 2.5, 2.5, 0, 18, ah + 30)
    for k in range(int((ah - 30) / 26)):
        y = 40 + k * 26
        cx_, cz_ = ax + R0 * ux, az + R0 * uz
        P.extrude([[(cx_ - 13 * tx - 1.5 * ux, cz_ - 13 * tz - 1.5 * uz), (cx_ + 13 * tx - 1.5 * ux, cz_ + 13 * tz - 1.5 * uz),
                    (cx_ + 13 * tx + 1.5 * ux, cz_ + 13 * tz + 1.5 * uz), (cx_ - 13 * tx + 1.5 * ux, cz_ - 13 * tz + 1.5 * uz)]], (0, y, 0), X, Z, Y, 3)
    # pipe rack: three bents of I-beams, ties along x at the top
    t, b_, d = 5, 24, 24
    ibeam = [(-b_ / 2, -d / 2), (b_ / 2, -d / 2), (b_ / 2, -d / 2 + t), (t / 2, -d / 2 + t), (t / 2, d / 2 - t), (b_ / 2, d / 2 - t),
             (b_ / 2, d / 2), (-b_ / 2, d / 2), (-b_ / 2, d / 2 - t), (-t / 2, d / 2 - t), (-t / 2, -d / 2 + t), (-b_ / 2, -d / 2 + t)]
    top = 250
    for x in (-210, 0, 210):
        for z in (-70, 70):
            P.extrude([[(u + x, v + z) for u, v in ibeam]], (0, 0, 0), X, Z, Y, top, step=25)
        P.extrude([[(u + 0, v + top + d / 2) for u, v in [(q[1], q[0]) for q in ibeam]]], (x, 0, -95), X, Y, Z, 190, step=25)
    for z in (-70, 70):
        P.extrude([[(u + z, v + top + d / 2) for u, v in [(q[1], q[0]) for q in ibeam]]], (-232, 0, 0), Z, Y, X, 464, step=24)
    # pipes on the rack, tank shell to tank shell, with a flange at each nozzle
    for z, r in ((-42, 22), (4, 18), (46, 15)):
        y = top + d + r
        x0 = ax + math.sqrt(ar ** 2 - (z - az) ** 2) - 4
        x1 = bx - math.sqrt(br ** 2 - (z - bz) ** 2) + 4
        P.extrude([circle(r, 32)], (x0, y, z), Z, Y, X, x1 - x0, caps=(False, False), step=24)
        for xf, n_ in ((x0 + 26, 1), (x1 - 34, -1)):
            P.extrude([circle(r + 9, 32)], (xf, y, z), Z, Y, X, 8)
    shed, openings, annex, annex_win = factory_shed()
    chim, smoke, smoke_box = chimney(480, -600, 760)
    slab = Part().extrude([rect(1010, 14, -275, -7)], (-760, 0, 0), Z, Y, X, 1410)   # concrete floor plate
    return _svg([(slab, 'c'), (base, 'c'), (shed, 's'), (openings, 's'), (annex, 's'), (annex_win, 's'), (chim, 's'), (P, 's')], smoke, smoke_box, staged=True)


def factory_shed():
    """The main shed behind the tank yard: clad walls and a sawtooth roof whose glazed faces catch the light."""
    X0, X1, Z0, Z1, H, n, rise = -560, 340, -720, -380, 300, 5, 80
    tw = (X1 - X0) / n
    prof = [(X0, 0), (X1, 0), (X1, H)]
    for k in range(n):
        xl = X1 - (k + 1) * tw
        prof += [(xl, H + rise)] + ([(xl, H)] if k < n - 1 else [])
    shed = Part().extrude([prof], (0, 0, Z0), X, Y, Z, Z1 - Z0, step=40)
    shed.faces = [(l, nn, 'g' if nn[0] < -0.99 and min(q[1] for q in l[0]) >= H - 1 else c) for l, nn, c in shed.faces]
    from iso import shade, view
    fb, sb = shade(view(Z)), shade(view(NX))                                # front and side wall bands
    op = Part()
    zf = Z1 + 0.8
    rectf = lambda xa, xb, ya, yb, c: op.face([[(xa, ya, zf), (xb, ya, zf), (xb, yb, zf), (xa, yb, zf)]], Z, cls=c)
    bays = [(-470, -340), (-250, -120), (120, 250)]
    WB = (214, 252)
    rectf(X0 + 30, X1 - 30, *WB, 'g')                                      # window band
    for xa, xb in bays:                                                     # roller shutters: slats
        for k in range(10):
            rectf(xa, xb, k * 16, k * 16 + 16, 'h' if k % 2 else max(0, fb - 6))
        rectf(xa - 6, xb + 6, 160, 166, max(0, fb - 3))                     # lintel
    for x in range(int(X0) + 14, int(X1) - 8, 26):                          # cladding ribs, clear of doors and windows
        door = any(xa - 8 <= x <= xb + 8 for xa, xb in bays)
        for ya, yb in ((166 if door else 0, WB[0]), (WB[1], H - 4)):
            if yb > ya:
                rectf(x, x + 4, ya, yb, max(0, fb - 2))
    xs = X0 - 0.8                                                           # side wall ribs
    for z in range(int(Z0) + 14, int(Z1) - 8, 26):
        op.face([[(xs, 0, z), (xs, 0, z + 4), (xs, H - 4, z + 4), (xs, H - 4, z)]], NX, cls=max(0, sb - 2))
    for xa, xb in bays:                                                     # canopy over each bay
        op.extrude([rect(xb - xa + 30, 6, (xa + xb) / 2, 176)], (0, 0, Z1), X, Y, Z, 46)

    # office block against the side wall: flat roof with a parapet, windows and an entrance
    ax0, ax1, az0, az1, ah = X0 - 150, X0, Z1 - 170, Z1, 150
    annex = Part().extrude([rect(ax1 - ax0, ah, (ax0 + ax1) / 2, ah / 2)], (0, 0, az0), X, Y, Z, az1 - az0, step=30)
    annex.extrude([rect(ax1 - ax0 + 8, 12, (ax0 + ax1) / 2, ah + 6)], (0, 0, az0 - 4), X, Y, Z, az1 - az0 + 8)
    aw = Part()
    zf2, xf2 = az1 + 0.8, ax0 - 0.8
    for ya in (30, 92):                                                     # two rows of windows on the front
        for xa in range(int(ax0) + 14, int(ax1) - 20, 34):
            if ya == 30 and xa > ax0 + 80:
                continue
            aw.face([[(xa, ya, zf2), (xa + 24, ya, zf2), (xa + 24, ya + 38, zf2), (xa, ya + 38, zf2)]], Z, cls='g')
    aw.face([[(ax0 + 96, 0, zf2), (ax0 + 136, 0, zf2), (ax0 + 136, 66, zf2), (ax0 + 96, 66, zf2)]], Z, cls='h')   # entrance
    for ya in (30, 92):                                                     # windows on the side
        for za in range(int(az0) + 14, int(az1) - 20, 34):
            aw.face([[(xf2, ya, za), (xf2, ya, za + 24), (xf2, ya + 38, za + 24), (xf2, ya + 38, za)]], NX, cls='g')
    return shed, op, annex, aw


def chimney(cx, cz, top):
    """A tapering stack with maroon bands near the top, a lip, and smoke drifting off it."""
    from iso import shade, view, screen
    rr = lambda y: 46 - 14 * y / top
    ys = [i * 40 for i in range(int(top / 40) + 1)]
    c = Part()
    for y0, y1 in zip(ys, ys[1:]):
        seg = revolve(Part(), cx, cz, [(rr(y0), y0), (rr(y1), y1)], n=40)
        red = y0 >= top - 200 and ((y0 - (top - 200)) // 40) % 2 == 0
        c.faces += [(l, nn, f'r{shade(view(nn))}' if red else cl) for l, nn, cl in seg.faces]
    revolve(c, cx, cz, [(rr(top) + 6, top - 10), (rr(top) + 6, top + 4), (rr(top) - 4, top + 4)], n=40)
    sx, sy = screen((cx, top + 4, cz))
    puffs = ''.join(f'<circle class="puff" cx="{sx:.0f}" cy="{sy:.0f}" r="{22 + k % 3 * 5}" style="animation-delay:-{k * 1.1:.1f}s"/>' for k in range(7))
    smoke = (f'<defs><filter id="soft" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="7"/></filter></defs>'
             f'<g class="smoke" filter="url(#soft)">{puffs}</g>')
    return c, smoke, (sx - 60, sy - 380, sx + 260, sy)



# ── 'We also deal in': one still per material, showing where it is mainly used ──
def _svg(layers, extra='', extra_box=None, staged=False):
    """layers: (part, class prefix) far to near. Prefix 's' takes the card's metal, 'b' its second metal.
    extra: markup drawn on top (smoke), extra_box its screen box so the view includes it."""
    import re
    out, boxes = [], []
    for part, pre in layers:
        svg, box = render(part)
        if pre != 's':
            svg = re.sub(r'class="s(\d+|h)"', lambda m: f'class="{pre}{m.group(1)}"', svg)
        out.append(f'<g class="asm" style="--i:{len(out)}">{svg}</g>' if staged else svg); boxes.append(box)
    if extra_box:
        boxes.append(extra_box)
    x0 = min(b[0] for b in boxes); y0 = min(b[1] for b in boxes)
    x1 = max(b[2] for b in boxes); y1 = max(b[3] for b in boxes)
    pad = 20
    return (f'<svg viewBox="{x0 - pad:.0f} {y0 - pad:.0f} {x1 - x0 + 2 * pad:.0f} {y1 - y0 + 2 * pad:.0f}" aria-hidden="true">'
            + ''.join(out) + extra + '</svg>')


def _depth(part):
    from iso import view
    pts = [q for loops, _, _ in part.faces for q in loops[0]]
    return sum(view(q)[2] for q in pts) / len(pts)


def use_aluminium():
    """Aluminium coil and a stack of sheet: what fabrication shops and HVAC duct makers buy."""
    from iso import shade, view
    # sheet stack, in front of the coil; thin gaps between sheets so the layers read
    stack = []
    for i in range(7):
        y, dx = i * 11, (-4, 3, -2, 5, -3, 2, 0)[i]
        stack.append(Part().extrude([rect(240, 8, 0, y + 4)], (-350 + dx, 0, 370), Z, Y, X, 400))
    # coil lying on its side, eye toward the camera, with the wound layers drawn on its face
    R, r, Wd = 150, 62, 190
    coil = Part().extrude([circle(R, 96), circle(r, 64)], (-150, R, 40), X, Y, Z, Wd)
    face_band = shade(view(Z))
    for k, rr in enumerate(range(r + 10, R, 9)):
        ring = [circle(rr + 1.6, 96), circle(rr, 96)]
        coil.face([[(-150 + u, R + v, 40 + Wd + 0.5) for u, v in ring[0]], [(-150 + u, R + v, 40 + Wd + 0.5) for u, v in ring[1]][::-1]], Z, cls=max(0, face_band - 3))
    coil.face([[(-150 + u, R + v, 40 + Wd + 0.6) for u, v in circle(r, 64)]], Z, cls='h')
    return _svg([(coil, 's')] + [(p_, 's') for p_ in stack])


def use_copper():
    """A copper line with brass fittings: a gate valve, a tee and an elbow up to a riser."""
    left = pipe_x(Part(), -560, -300, open0=True)
    valve = Part().extrude([hexagon(64)], (-300, 0, 0), Z, Y, X, 120)
    pipe_y(valve, 50, 170, x=-240, ro=11, open1=False)
    valve.extrude([circle(58)], (-240, 170, 0), X, Z, Y, 14)
    valve.extrude([circle(46)], (-240, 170, 0), X, Z, Y, 14)
    near = pipe_x(Part(), -180, -64)
    tee = Part()
    rs, rb, top = 54, 48, 170
    tee.extrude([circle(rs, 48)], (-64, 0, 0), Z, Y, X, 128, caps=(False, False), step=8)
    for x, nn in ((-64, NX), (64, X)):
        tee.face([[(x, v, u) for u, v in circle(rs, 48)], [(x, v, u) for u, v in circle(R_OUT, 48)][::-1]], nn)
    tee.extrude([circle(rb, 48)], (0, 40, 0), X, Z, Y, top - 40, caps=(False, False), step=10)
    ring = circle(rb, 48)
    tee.face([[(u, top, v) for u, v in ring], [(u * R_IN / rb, top, v * R_IN / rb) for u, v in ring][::-1]], Y)
    tee.face([[(u * R_IN / rb, top, v * R_IN / rb) for u, v in ring]], Y, cls='h')
    right = pipe_x(Part(), 64, 300)
    elbow = Part().elbow((300, 110, 0), NY, X, 110, 52, None, 0, math.pi / 2, seg=24, ring=32)
    riser = pipe_y(Part(), 110, 330, x=410)
    return _svg([(riser, 's'), (elbow, 'b'), (right, 's'), (tee, 'b'), (near, 's'), (valve, 'b'), (left, 's')])


def use_nickel():
    """A flanged process spool, the kind run in chemical plants: a flange pair bolted up, the pipe, a flange at the far end."""
    far = Part()
    far.extrude([circle(60, 48)], (160, 0, 0), Z, Y, X, 60, caps=(False, False))
    far.extrude([circle(104, 56)], (220, 0, 0), Z, Y, X, 24, caps=(True, True))
    spool = pipe_x(Part(), -460, 160)
    fl_a = Part()
    fl_a.extrude([circle(60, 48)], (-460, 0, 0), Z, Y, NX, 60, caps=(False, False))
    fl_a.extrude([circle(104, 56)], (-520, 0, 0), Z, Y, NX, 24, caps=(False, True))
    fl_b = Part()
    fl_b.extrude([circle(104, 56)], (-548, 0, 0), Z, Y, NX, 24, caps=(False, True))
    fl_b.extrude([circle(60, 48)], (-572, 0, 0), Z, Y, NX, 56, caps=(False, False))
    pipe_x(fl_b, -760, -628, open0=True)
    bolts, nuts = Part(), Part()
    for k in range(8):
        t = 2 * math.pi * k / 8 + math.pi / 8
        y, z = 80 * math.cos(t), 80 * math.sin(t)
        bolts.extrude([circle(8, 14)], (-608, y, z), Z, Y, X, 36, caps=(True, False))
        hex_nut(nuts, -594, -572, y, z)
    return _svg([(far, 's'), (spool, 's'), (fl_a, 's'), (fl_b, 's'), (bolts, 's'), (nuts, 's')])


USES = {'al': use_aluminium, 'cu': use_copper, 'ni': use_nickel}
