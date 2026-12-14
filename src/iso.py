"""A tiny 3D-to-SVG renderer for the product story.

Each product is built from simple solids (extruded profiles, tubes, a bent
elbow), drawn once with a fixed camera into flat shaded polygons. Shading is
written as classes s0 (darkest) to s6 (highlight), so the same drawing turns
stainless or mild steel just by changing CSS colours.
"""
import math

YAW, PITCH = math.radians(35), math.radians(24)
LIGHT = (-0.45, 0.75, 0.5)            # from the upper left, toward the viewer
_l = math.sqrt(sum(c * c for c in LIGHT))
LIGHT = tuple(c / _l for c in LIGHT)


def view(p):
    """World (x right, y up, z toward viewer) to view space (x right, y up, z toward viewer)."""
    x, y, z = p
    c, s = math.cos(YAW), math.sin(YAW)
    x, z = x * c + z * s, -x * s + z * c
    c, s = math.cos(PITCH), math.sin(PITCH)
    y, z = y * c - z * s, y * s + z * c
    return x, y, z


def screen(p):
    x, y, _ = view(p)
    return x, -y


def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def norm(a):
    l = math.sqrt(sum(c * c for c in a)) or 1
    return (a[0] / l, a[1] / l, a[2] / l)
def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


class Part:
    """A rigid group of faces. Each face: (loops of 3D points, outward normal)."""

    def __init__(self):
        self.faces = []
        self.labels = []

    def face(self, loops, n, cls=None):
        self.faces.append((loops, norm(n), cls))

    def label(self, p, text, anchor='start', target=None):
        """A name at p; with target, a leader line runs from the name to that point on the part."""
        self.labels.append((p, text, anchor, target))

    def extrude(self, loops2d, origin, U, V, W, length, caps=(True, True), step=None):
        """Profile drawn in (u, v), swept along W for `length`. loops2d[0] is the outline, the rest are holes."""
        P = lambda u, v, w: add(add(add(origin, mul(U, u)), mul(V, v)), mul(W, w))
        fixed = []
        for i, loop in enumerate(loops2d):
            area = sum(loop[k][0] * loop[(k + 1) % len(loop)][1] - loop[(k + 1) % len(loop)][0] * loop[k][1] for k in range(len(loop)))
            if (area > 0) != (i == 0):
                loop = loop[::-1]          # outline counter-clockwise, holes clockwise
            fixed.append(loop)
        if caps[0]:
            self.face([[P(u, v, 0) for u, v in l] for l in fixed], mul(W, -1))
        if caps[1]:
            self.face([[P(u, v, length) for u, v in l] for l in fixed], W)
        for loop in fixed:
            for k in range(len(loop)):
                (u0, v0), (u1, v1) = loop[k], loop[(k + 1) % len(loop)]
                n = add(mul(U, v1 - v0), mul(V, -(u1 - u0)))
                # long walls are cut into short pieces so they sort correctly against parts crossing them
                cuts = max(1, int(length / step)) if step else 1
                for c in range(cuts):
                    w0, w1 = length * c / cuts, length * (c + 1) / cuts
                    self.face([[P(u0, v0, w0), P(u1, v1, w0), P(u1, v1, w1), P(u0, v0, w1)]], n)
        return self

    def elbow(self, center, A, B, R, r_out, r_in, a0, a1, seg=18, ring=28):
        """A bend of radius R around `center`, in the plane of unit vectors A and B, from angle a0 to a1."""
        N = norm(cross(A, B))
        def radial(t): return add(mul(A, math.cos(t)), mul(B, math.sin(t)))
        def pt(t, phi, r): return add(add(center, mul(radial(t), R + r * math.cos(phi))), mul(N, r * math.sin(phi)))
        def nrm(t, phi): return add(mul(radial(t), math.cos(phi)), mul(N, math.sin(phi)))
        for i in range(seg):
            t0, t1 = a0 + (a1 - a0) * i / seg, a0 + (a1 - a0) * (i + 1) / seg
            for j in range(ring):
                p0, p1 = 2 * math.pi * j / ring, 2 * math.pi * (j + 1) / ring
                pm, tm = (p0 + p1) / 2, (t0 + t1) / 2
                self.face([[pt(t0, p0, r_out), pt(t1, p0, r_out), pt(t1, p1, r_out), pt(t0, p1, r_out)]], nrm(tm, pm))
                if r_in:
                    self.face([[pt(t0, p0, r_in), pt(t1, p0, r_in), pt(t1, p1, r_in), pt(t0, p1, r_in)]], mul(nrm(tm, pm), -1))
        return self


# ── 2D profiles ──
def circle(r, n=64, rot=0.0):
    return [(r * math.cos(rot + 2 * math.pi * i / n), r * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)]

def rect(w, h, cx=0, cy=0):
    return [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]

def hexagon(r):
    return circle(r, 6, math.pi / 6)

def angle_profile(a, b, t):
    """An L: leg `a` along u, leg `b` along v, thickness t."""
    return [(0, 0), (a, 0), (a, t), (t, t), (t, b), (0, b)]

def channel_profile(d, f, t):
    """A channel (C): depth d along v, flanges f along u."""
    return [(0, 0), (f, 0), (f, t), (t, t), (t, d - t), (f, d - t), (f, d), (0, d)]


# ── drawing ──
BANDS = 16


def shade(vn):
    """Metal shading in view space: the reflected view ray picks up a bright sky, a long softbox
    highlight and a darker floor, plus some direct light. Returns a band 0 (dark) .. 15 (highlight);
    each material colours the bands its own way (CSS), so stainless reads as chrome and mild steel
    as dull mill scale from the same drawing."""
    nx, ny, nz = vn
    ry = 2 * nz * ny                                   # reflection of the view ray (0, 0, -1), its up part
    sky = min(1.0, max(0.0, (ry + 0.3) / 1.1))
    sky = sky * sky * (3 - 2 * sky)
    softbox = math.exp(-((ry - 0.45) / 0.14) ** 2)
    lam = max(0.0, nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2])
    t = 0.14 + 0.42 * sky + 0.3 * lam + 0.55 * softbox
    return min(BANDS - 1, max(0, round(t * (BANDS - 1))))


def render(part):
    """Render one part. Returns (svg markup, screen bbox)."""
    drawn = []
    for loops, n, cls in part.faces:
        vn = view(n)
        if vn[2] <= 1e-6:
            continue                                  # facing away
        depth = sum(view(p)[2] for p in loops[0]) / len(loops[0])
        drawn.append((depth, cls if cls is not None else shade(vn), loops))
    drawn.sort(key=lambda d: d[0])                    # far first
    out, cur_cls, cur_d, xs, ys = [], None, [], [], []
    for _, cls, loops in drawn:
        d = ''
        for loop in loops:
            pts = [screen(p) for p in loop]
            xs += [p[0] for p in pts]; ys += [p[1] for p in pts]
            d += 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + 'Z'
        if cls != cur_cls and cur_d:
            out.append(f'<path class="s{cur_cls}" d="{"".join(cur_d)}"/>'); cur_d = []
        cur_cls = cls; cur_d.append(d)
    if cur_d:
        out.append(f'<path class="s{cur_cls}" d="{"".join(cur_d)}"/>')
    for p, text, anchor, target in part.labels:
        x, y = screen(p)
        if target:
            tx, ty = screen(target)
            lx = x + (-8 if anchor == 'start' else 8 if anchor == 'end' else 0)
            out.append(f'<path class="lead" d="M{lx:.1f} {y - 9:.1f}L{tx:.1f} {ty:.1f}"/><circle class="lead-dot" cx="{tx:.1f}" cy="{ty:.1f}" r="6"/>')
            xs.append(tx); ys.append(ty)
        out.append(f'<text class="lbl" x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}">{text}</text>')
        w = len(text) * 15                            # rough label width, so the box includes the whole word
        lo, hi = {'start': (x, x + w), 'end': (x - w, x), 'middle': (x - w / 2, x + w / 2)}[anchor]
        xs += [lo, hi]; ys += [y - 24, y]
    box = (min(xs), min(ys), max(xs), max(ys)) if xs else (0, 0, 0, 0)
    return ''.join(out), box


def floor_at(sx, sy, y=0.0):
    """The world point on the plane at height y that lands on screen point (sx, sy)."""
    # screen is linear in world x and z (y fixed): solve the 2x2 system numerically
    o = screen((0, y, 0)); ex = screen((1, 0, 0)); ez = screen((0, 0, 1))
    a, b, c, d = ex[0], ez[0], ex[1], ez[1]
    det = a * d - b * c
    tx, ty = sx - o[0], sy - o[1]
    return ((tx * d - b * ty) / det, y, (a * ty - c * tx) / det)


def offset(v):
    """A world-space move, as a screen-space (dx, dy)."""
    x, y = screen(v)
    return round(x, 1), round(y, 1)
