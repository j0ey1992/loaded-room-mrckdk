"""Skyline Airport: an airfield and a glass terminal on a deck in the middle of a city, at sunset.
Behind the deck the towers rise in front of the evening sky; in front of it one looks down on roofs and streets."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'source'))
from kit import *
from parts import *
import plane as PL

HEIGHT = 10.6
SINK = -2.5                       # how deep the streets lie
UP = LEVEL                        # height of the gate floor
X0, X1, Y0, Y1 = 4.6, 35.62, 3.7, 34.62   # the deck

# ---------------------------------------------------------------- materials of our own
def facade(name, wall, glass='#1b2c4d', share=.42, cu=.24, cv=.30, mu=.16, mv=.2, tones=('#f07a2e', '#ffab52', '#ffd596'), power=.95, rough=.6, metal=0, round_=0, strips=False):
    """A wall full of windows. Some are lit, each house has its own pattern."""
    if name in M: return M[name]
    m = mat(name, wall, rough, metal, ao=0); n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    def q(op, *a):
        t = n.new('ShaderNodeMath'); t.operation = op
        for i, v in enumerate(a):
            if hasattr(v, 'links'): l.new(v, t.inputs[i])
            else: t.inputs[i].default_value = v
        return t.outputs[0]
    tc = n.new('ShaderNodeTexCoord'); s = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], s.inputs[0]); g = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Normal'], g.inputs[0])
    side = q('GREATER_THAN', q('ABSOLUTE', g.outputs[0]), .5); flat = q('LESS_THAN', q('ABSOLUTE', g.outputs[2]), .5)
    if round_: u = q('MULTIPLY', q('ARCTAN2', s.outputs[1], s.outputs[0]), round_); side = q('MULTIPLY', side, 0)
    else: u = q('ADD', q('MULTIPLY', s.outputs[1], side), q('MULTIPLY', s.outputs[0], q('SUBTRACT', 1, side)))
    U = q('ADD', q('DIVIDE', u, cu), 100.5); V = q('ADD', q('DIVIDE', s.outputs[2], cv), 100.5)
    fu = q('FRACT', U); fv = q('FRACT', V)
    mask = q('MULTIPLY', flat, q('MULTIPLY', q('MULTIPLY', q('GREATER_THAN', fu, mu), q('LESS_THAN', fu, 1 - mu)), q('MULTIPLY', q('GREATER_THAN', fv, mv), q('LESS_THAN', fv, 1 - mv))))
    c = n.new('ShaderNodeCombineXYZ'); l.new(q('FLOOR', q('DIVIDE', U, 5 if strips else 1)), c.inputs[0]); l.new(q('FLOOR', V), c.inputs[1])
    oi = n.new('ShaderNodeObjectInfo'); l.new(q('ADD', q('FLOOR', q('MULTIPLY', oi.outputs['Random'], 999)), q('MULTIPLY', side, 57)), c.inputs[2])
    w = n.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions = '3D'; l.new(c.outputs[0], w.inputs['Vector']); lit = q('MULTIPLY', q('LESS_THAN', w.outputs['Value'], share), mask)
    r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; r.color_ramp.interpolation = 'CONSTANT'
    while len(e) < len(tones): e.new(.5)
    for i, (k, t) in enumerate(zip(e, tones)): k.position = i / len(tones); k.color = lin(t)
    cs = n.new('ShaderNodeSeparateColor'); l.new(w.outputs['Color'], cs.inputs[0]); l.new(cs.outputs[1], r.inputs[0])
    def mix(f, a, b_):
        x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; l.new(f, x.inputs['Factor'])
        for i, v in (('A', a), ('B', b_)):
            if hasattr(v, 'links'): l.new(v, x.inputs[i])
            else: x.inputs[i].default_value = lin(v)
        return x.outputs['Result']
    l.new(mix(lit, mix(mask, wall, glass), '#3a2412'), b.inputs['Base Color'])
    l.new(r.outputs[0], b.inputs['Emission Color']); l.new(q('MULTIPLY', lit, q('ADD', power * .55, q('MULTIPLY', cs.outputs[2], power * .8))), b.inputs['Emission Strength'])
    l.new(q('SUBTRACT', rough, q('MULTIPLY', mask, rough - .12)), b.inputs['Roughness'])
    return m

def sky_paper():
    """Evening from floor to ceiling, as light."""
    m = bpy.data.materials.new('evening'); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; n.clear()
    g = n.new('ShaderNodeNewGeometry'); s = n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'], s.inputs[0]); a = n.new('ShaderNodeMapRange'); a.inputs[1].default_value = -1; a.inputs[2].default_value = HEIGHT; l.new(s.outputs[2], a.inputs[0])
    r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; stops = ((0, '#ffc173'), (.28, '#ff9a5e'), (.48, '#f26d6c'), (.68, '#b04f8e'), (.86, '#64409a'), (1, '#3b2f7c'))
    while len(e) < len(stops): e.new(.5)
    for k, (p, c) in zip(e, stops): k.position = p; k.color = lin(c)
    l.new(a.outputs[0], r.inputs[0]); t = n.new('ShaderNodeEmission'); t.inputs[1].default_value = .95; l.new(r.outputs[0], t.inputs[0]); o = n.new('ShaderNodeOutputMaterial'); l.new(t.outputs[0], o.inputs[0]); return m

def glassy(name, color, seethrough):
    return mat(name, color, .06, coat=.6, trans=seethrough, ao=0)

def cyl(r, h, x, y, z, m, b=.02, seg=48): return disc(r, h, x, -y, z, m, b, seg)
def rod(a, b, r, m): return tube([(a[0], -a[1], a[2]), (b[0], -b[1], b[2])], r, m, res=2)

def words(s, x, y, z, size, m, wall='right', depth=.03, bold=.012, align='CENTER', turn=None):
    """Raised letters. wall 'right' faces down to the left, 'left' faces down to the right, 'floor' lies flat."""
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.extrude = depth; c.offset = bold * size; c.align_x = align; c.align_y = 'CENTER'; c.bevel_depth = 0
    o = bpy.data.objects.new('t', c); e = dict(right=(pi / 2, 0, 0), left=(pi / 2, 0, pi / 2), floor=(0, 0, turn or 0))[wall]; o.matrix_world = T(x, -y, z, *e); return add(o, m, smooth=False)

def neon(s, x, y, z, size, color, wall='right', board='#1d1730', pad_=.24, power=3.2):
    """A sign: a dark board with a bright rim and shining letters."""
    c = mat('neon' + color, color, emit=power * .45); w = len(s) * size * .66 + pad_ * 2; h = size * 1.05 + pad_; b = mat('board' + board, board, .35, coat=.4, ao=0)
    if wall == 'right':
        bx(x - w / 2, x + w / 2, y - .12, y, z - h / 2, z + h / 2, b, .05); ringline(outline(w - .06, h - .06, .06, 4), .016, c, x, -y - .005, z, rx=pi / 2); words(s, x, y + .03, z, size, c, wall)
    else:
        bx(x - .12, x, y - w / 2, y + w / 2, z - h / 2, z + h / 2, b, .05); ringline(outline(w - .06, h - .06, .06, 4), .016, c, x + .005, -y, z, rx=pi / 2, rz=pi / 2); words(s, x + .03, y, z, size, c, wall)

# ---------------------------------------------------------------- the city
PAL = [('#2f3a66', '#19294b'), ('#5a3f63', '#241f42'), ('#7b4a4f', '#2a2036'), ('#36566f', '#17344f'), ('#8a6a58', '#33283a'), ('#403566', '#1c1d45'), ('#a3705a', '#3a2738'), ('#28476a', '#122b4c')]
def F(i, **k): k['share'] = k.get('share', .42) * .72; a, b = PAL[i % len(PAL)]; return facade('f%d%s' % (i % len(PAL), str(sorted(k.items()))), a, b, **k)
def roof_things(x0, x1, y0, y1, z, q, n=3):
    a = mat('duct', '#8d8aa0', .45, metal=.3, ao=0); d = mat('ductdark', '#3a3850', .6, ao=0); red = mat('redlamp', '#ff3b3b', emit=5)
    for _ in range(n):
        w, e = q.uniform(.22, .45), q.uniform(.22, .45); x = q.uniform(x0 + .15, max(x0 + .16, x1 - w - .15)); y = q.uniform(y0 + .15, max(y0 + .16, y1 - e - .15)); h = q.uniform(.12, .3)
        bx(x, x + w, y, y + e, z, z + h, q.choice((a, d)), .025, seg=2); cyl(min(w, e) * .33, .03, x + w / 2, y + e / 2, z + h, d, .008, 20)
def water_tank(x, y, z, s=1):
    w = mat('tankwood', '#7a4a33', .7, kind='wood', ao=0); d = mat('ductdark', '#3a3850', .6, ao=0)
    for a in (-1, 1):
        for b in (-1, 1): bx(x + a * .13 * s - .015, x + a * .13 * s + .015, y + b * .13 * s - .015, y + b * .13 * s + .015, z, z + .3 * s, d, 0)
    cyl(.23 * s, .36 * s, x, y, z + .28 * s, w, .01, 24); lathe([(.26 * s, 0), (.02, .17 * s)], x, -y, z + .64 * s, d, 24)
def tower(x0, x1, y0, y1, h, i, q, z=SINK, style=None):
    """One house, shaped by its style. No two neighbours get the same."""
    trim = mat('trim%d' % (i % 4), ('#d9a75c', '#c9c3d8', '#e58a62', '#4e5f8f')[i % 4], .35, metal=.5, ao=0); d = mat('ductdark', '#3a3850', .6, ao=0); w, e = x1 - x0, y1 - y0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    style = style if style is not None else i % 6; roof = mat('roof%d' % (i % 3), ('#3b3452', '#4a3a4c', '#2e3a55')[i % 3], .8, ao=0); red = mat('redlamp', '#ff3b3b', emit=5)
    if style == 0:                                                    # tall fins
        f = F(i, cu=.2, cv=.26, share=.5); bx(x0, x1, y0, y1, z, h, f, .02, seg=2); n = max(3, int(w / .42))
        for k in range(n + 1): a = x0 + w * k / n; bx(a - .03, a + .03, y1 - .02, y1 + .07, z, h + .12, trim, .008, seg=1)
        n = max(3, int(e / .42))
        for k in range(n + 1): a = y0 + e * k / n; bx(x1 - .02, x1 + .07, a - .03, a + .03, z, h + .12, trim, .008, seg=1)
        bx(x0 + .1, x1 - .1, y0 + .1, y1 - .1, h, h + .06, roof, .01); roof_things(x0, x1, y0, y1, h + .06, q)
    elif style == 1:                                                  # steps up to a spire
        f = F(i, cu=.22, cv=.32, mu=.22, share=.45); t = z; s = 0
        for a, b in ((0, .55), (.12, .78), (.24, .92), (.34, 1)):
            t1 = z + (h - z) * b; bx(x0 + w * a, x1 - w * a, y0 + e * a, y1 - e * a, t, t1, f, .02, seg=2); bx(x0 + w * a - .05, x1 - w * a + .05, y0 + e * a - .05, y1 - e * a + .05, t1 - .05, t1 + .05, trim, .02, seg=2); t = t1
        lathe([(.12, 0), (.07, .25), (.05, .3), (.015, 1.1)], cx, -cy, h + .04, trim, 16); ball(.04, cx, -cy, h + 1.16, red)
    elif style == 2:                                                  # round
        r = min(w, e) / 2; f = F(i, cu=.24, cv=.28, round_=r, share=.55, strips=True); lathe([(r, 0), (r, h - z)], cx, -cy, z, f, 64)
        t = z + .6
        while t < h: lathe([(r + .01, 0), (r + .06, .02), (r + .06, .05), (r + .01, .07)], cx, -cy, t, trim, 64, cap=False); t += .84
        cyl(r + .08, .1, cx, cy, h, trim, .03, 64); cyl(r * .55, .3, cx, cy, h + .1, roof, .05); cyl(r * .6, .05, cx, cy, h + .4, mat('halo', '#ff9f45', emit=1.15), .01)
    elif style == 3:                                                  # shifted glass boxes
        f = F(i, cu=.3, cv=.24, mu=.05, mv=.14, share=.38, strips=True); n = 3
        for k in range(n):
            t0 = z + (h - z) * k / n; t1 = z + (h - z) * (k + 1) / n; o = (.0, .14, .04)[k]; bx(x0 + o, x1 - .14 + o, y0 + .14 - o, y1 - o, t0, t1 - .05, f, .03, seg=2); bx(x0 + .1, x1 - .1, y0 + .1, y1 - .1, t1 - .06, t1, d, 0)
        bx(x0 + .04, x1 - .1, y0 + .1, y1 - .04, h - .02, h + .06, trim, .02); roof_things(x0, x1 - .1, y0 + .1, y1, h + .06, q, 2)
    elif style == 4:                                                  # brick with cornice and a water tank
        f = F(i, cu=.3, cv=.36, mu=.27, mv=.24, share=.5); bx(x0, x1, y0, y1, z, h, f, .015, seg=2)
        bx(x0 - .06, x1 + .06, y0 - .06, y1 + .06, h - .12, h + .06, trim, .03); bx(x0 + .08, x1 - .08, y0 + .08, y1 - .08, h + .06, h + .065, roof, 0); water_tank(x0 + w * .35, y0 + e * .4, h + .05, 1.05); roof_things(cx, x1, cy, y1, h + .05, q, 1)
    else:                                                             # a crown of light and a garden
        f = F(i, cu=.26, cv=.3, mu=.12, share=.42); bx(x0, x1, y0, y1, z, h, f, .06, seg=3); g = mat('halo', '#ff9f45', emit=1.15)
        for a in (h - .5, h - .1): bx(x0 - .03, x1 + .03, y0 - .03, y1 + .03, a, a + .06, g, .01, seg=1)
        bx(x0 + .06, x1 - .06, y0 + .06, y1 - .06, h, h + .08, mat('roofgreen', '#2f6b4d', .9, vary=.3, ao=0), .02)
        for _ in range(5): r = q.uniform(.1, .18); ball(r, q.uniform(x0 + .25, x1 - .25), -q.uniform(y0 + .25, y1 - .25), h + .08 + r * .7, mat('bush%d' % q.randrange(3), q.choice(('#3f8f5a', '#e2679a', '#5fae55')), .8, bump=.6, scale=20, ao=0))
def car(x, y, along, c, z=SINK, s=1, back=False):
    m = mat('car' + c, c, .25, coat=.6, ao=0); g = mat('carglass', '#0f1626', .1, ao=0); hd = mat('head', '#fff2cf', emit=6); tl = mat('tailred', '#ff2f2f', emit=5); L, Q = .42 * s, .19 * s
    f = (lambda a0, a1, b0, b1, z0, z1, mm, r: bx(x + a0, x + a1, y + b0, y + b1, z0, z1, mm, r, seg=2)) if along else (lambda a0, a1, b0, b1, z0, z1, mm, r: bx(x + b0, x + b1, y + a0, y + a1, z0, z1, mm, r, seg=2))
    f(-L, L, -Q, Q, z + .05, z + .2 * s + .03, m, .05); f(-L * .55, L * .35, -Q * .85, Q * .85, z + .2 * s, z + .37 * s, g, .06); f(-L * .45, L * .25, -Q * .75, Q * .75, z + .35 * s, z + .39 * s, m, .02)
    a, b = (hd, tl) if not back else (tl, hd)
    for k in (-.6, .6): f(L - .02, L + .015, Q * k - .03, Q * k + .03, z + .11, z + .17, a, .005); f(-L - .015, -L + .02, Q * k - .03, Q * k + .03, z + .11, z + .17, b, .005)
def palm_tree(x, y, z, h, q, s=1.):
    b = mat('bark', '#7d5638', .85, bump=.5, scale=30, ao=0); lean = q.uniform(-.2, .2); tip = (x + lean, -y + lean * .5, z + h); limb([(x, -y, z), (x + lean * .3, -y + lean * .1, z + h * .5), tip], .085 * s, .05 * s, b, 12)
    V, Fc, C = [], [], []
    for i in range(11): blade(V, Fc, C, tip, i * 2 * pi / 11 + q.uniform(-.15, .15), q.uniform(.95, 1.2) * s, .3 * s, .75, 1.9, lin('#1c6b45'), lin('#7ccf5e'), 9, .3)
    for i in range(6): blade(V, Fc, C, tip, i * 2 * pi / 6 + .3, .8 * s, .26 * s, 1.15, 1.5, lin('#2c8a50'), lin('#a4e06c'), 9, .3)
    coloured(V, Fc, C, mat('frond', rough=.5, attr=True, ao=0))
def lit_tree(x, y, z, q, r=.42, col=('#e2679a', '#ff9fc0')):
    rod((x, y, z), (x, y, z + .5), .05, mat('bark', '#7d5638', .85, ao=0)); P = []; N = []
    for _ in range(900):
        u, a = q.uniform(-.6, 1), q.uniform(0, 6.283); s = math.sqrt(max(0, 1 - u * u)); n = Vector((s * math.cos(a), s * math.sin(a), u)); P.append((x + n.x * r, -y + n.y * r, z + .75 + n.z * r * .8)); N.append(n)
    ball(r * .86, x, -y, z + .75, mat('core' + col[0], col[0], .9, ao=0)); coloured(*leaves(P, N, .085, col), mat('leafs', rough=.6, attr=True, ao=0))

def city():
    q = random.Random(11); street = mat('street', '#2a2540', .28, coat=.5, vary=.15, ao=0); curb = mat('curb', '#575070', .7, ao=0); lane = mat('lane', '#ffb84d', emit=1.3); white = mat('laneglow', '#cfd6ff', emit=.7)
    bx(-.5, 40.2, -.5, 38.6, SINK - .28, SINK, street, .02)
    # Behind: three rows of towers, the tallest at the corner of the sky.
    def row(along, lo, hi, a, b, h0, h1, seed, skip=()):
        p = random.Random(seed); t = a; k = seed; last = -1; seen = []
        while t < b - .7:
            w = min(p.uniform(1.25, 2.2), b - t); d0 = lo + p.uniform(0, .25); d1 = hi - p.uniform(0, .25); f = (t - a) / (b - a); h = (h0 + (h1 - h0) * f) * p.uniform(.74, 1.12); k += p.choice((1, 1, 3, 5, 7)) if k % 6 not in (0, 1) else 1; k += (k % 6 == last % 6 or k % 6 == 2 and 2 in seen[-4:]); last = k; seen.append(k % 6)
            if any(s0 < t + w and t < s1 for s0, s1 in skip): h *= .36
            if True:
                (tower(t, t + w, d0, d1, h, k, p) if along else tower(d0, d1, t, t + w, h, k, p))
            t += w + p.uniform(.14, .42)
    row(True, -.3, 1.3, 1.4, 41, 8.6, 5.2, 3, ((12, 16.2),)); row(True, 1.75, 3.35, 2.2, 36.3, 6.2, 3.6, 8, ((11, 14.5), (24.6, 27.4)))
    row(False, -.3, 1.35, 1.4, 39, 8.4, 4.6, 5, ((11.4, 15.8),)); row(False, 1.9, 3.7, 4.0, 38, 5.6, 1.6, 14, ((10.8, 14.5), (25, 27.6)))
    # Right of the airfield: towers standing beside the deck.
    row(False, 36.4, 38.0, 4.2, 18.3, 3.6, 2.4, 21); row(False, 38.4, 39.9, 5.5, 20.0, 4.6, 2.6, 33)
    # In front one looks down on roofs, gardens and streets.
    row(False, 36.6, 38.0, 19.2, 36.2, -.7, -.9, 41); row(False, 38.9, 40.1, 21.0, 36.8, .3, -.5, 47)
    row(True, 35.9, 37.0, 5.5, 34.4, -.8, -.9, 52); row(True, 37.7, 38.5, 6.5, 37.6, .1, -.7, 61)
    for a in np.arange(5, 39, .62): bx(a, a + .3, 37.33, 37.37, SINK, SINK + .012, lane, 0)
    for a in np.arange(20, 38, .62): bx(38.43, 38.47, a, a + .3, SINK, SINK + .012, lane, 0)
    for i, a in enumerate(np.arange(6, 39, 1.25)): car(a + q.uniform(-.2, .2), 37.33 + (-.17 if i % 2 else .17), True, q.choice(('#ffb21f', '#e8554d', '#e9e4f2', '#3aa7a0', '#8a63d2')), s=.62, back=i % 2 == 0)
    for i, a in enumerate(np.arange(20, 38, 1.3)): car(38.45 + (-.17 if i % 2 else .17), a, False, q.choice(('#ffb21f', '#e8554d', '#e9e4f2', '#3aa7a0', '#8a63d2')), s=.62, back=i % 2 == 0)
    # What people remember: a rooftop pool, a helipad and two signs.
    red = mat('redlamp', '#ff3b3b', emit=5)
    neon('PALMS', 24.5, 1.6, 7.3, .62, '#ff5f9e'); neon('JAZZ', 1.4, 21, 5.4, .62, '#36e0d0', 'left'); neon('NOODLES', 2.0, 31.5, 3.3, .42, '#ffb03a', 'left')

def sky_wall():
    m = sky_paper(); frame = mat('frame', '#2b1f38', .5, coat=.2, ao=0); gold = mat('goldline', '#e0a559', .3, metal=.7, ao=0); y1 = D - .5; x1 = W - .5; b = SINK - .28
    bx(-.62, -.56, -.6, y1, b, HEIGHT - .3, m, 0); bx(-.6, x1, -.62, -.56, b, HEIGHT - .3, m, 0)
    sun = mat('sun', '#ffe9a8', emit=1.0)
    o = disc(1.75, .02, 0, 0, 0, sun, .004, 96); o.matrix_world = T(-.54, -13.4, 4.9, ry=pi / 2)
    ring = mat('sunring', '#ffbf78', emit=.95); o = disc(2.15, .01, 0, 0, 0, ring, .002, 96); o.matrix_world = T(-.555, -13.4, 4.9, ry=pi / 2)
    def cloud_(left, a, z, w, c):
        k = mat('cloud' + c, c, emit=.9)
        for dx, dz, ww, hh in ((0, 0, 1, .34), (.12, .2, .5, .5), (-.17, .16, .34, .4), (.06, .42, .24, .36), (.3, .12, .3, .3)):
            L = w * ww; P = outline(L, hh, hh * .49, 8); o = extrude(P, .012, 0, 0, 0, k, 0); o.matrix_world = T(-.53, -(a + dx * w), z + dz, pi / 2, 0, pi / 2) if left else T(a + dx * w, .53, z + dz, pi / 2, 0, 0)
    for i, (l, a, z, w, c) in enumerate(((1, 6, 8.7, 3.4, '#ff9b86'), (1, 18.5, 7.6, 4.2, '#ffb27c'), (1, 28, 8.3, 3.2, '#e67f98'), (1, 36, 6.4, 3.6, '#ffb27c'), (0, 7, 9.1, 3.0, '#e67f98'), (0, 14.3, 7.6, 3.6, '#ffa583'), (0, 22, 8.7, 4.4, '#d9709b'), (0, 31, 7.4, 3.8, '#ff9b86'), (0, 38, 8.4, 3, '#d9709b'))): cloud_(l, a, z, w, c)
    bx(-.95, -.45, -.95, y1 + .02, HEIGHT - .3, HEIGHT, frame, .05); bx(-.46, x1 + .02, -.95, -.45, HEIGHT - .3, HEIGHT - .004, frame, .03)
    bx(-.95, -.45, y1 - .1, y1 + .14, b, HEIGHT, frame, .05); bx(x1 - .1, x1 + .14, -.95, -.45, b, HEIGHT, frame, .05)
    bx(-.46, -.43, -.4, y1 - .1, HEIGHT - .33, HEIGHT - .28, gold, 0); bx(-.4, x1 - .1, -.46, -.43, HEIGHT - .33, HEIGHT - .28, gold, 0)

# ---------------------------------------------------------------- the deck and the airfield
def deck():
    side = mat('deckside', '#6d6480', .7, bump=.2, ao=0); dark = mat('deckdark', '#2b2440', .6, ao=0); strip = mat('decklight', '#ffb765', emit=3)
    bx(X0, X1 - .06, Y0, Y1 - .06, -.9, -.06, side, .03); bx(X0 + .5, X1 - .7, Y0 + .5, Y1 - .7, SINK, -.9, dark, .02)
    bx(X0, X1 + .02, Y1 - .14, Y1 + .02, -.3, .1, side, .03); bx(X1 - .14, X1 + .02, Y0, Y1 + .02, -.3, .1, side, .03)
    bx(X0, X1, Y1 + .01, Y1 + .035, -.42, -.36, strip, 0); bx(X1 + .01, X1 + .035, Y0, Y1, -.42, -.36, strip, 0)
    a = X0 + .8
    while a < X1: bx(a - .16, a + .16, Y1 - .75, Y1 - .1, SINK, -.85, side, .04); lamp(a + .9, Y1 + .5, -1.3, 5); a += 2.6
    a = 6.
    while a < Y1: bx(X1 - .75, X1 - .1, a - .16, a + .16, SINK, -.85, side, .04); lamp(X1 + .5, a + .9, -1.3, 5); a += 2.6

def airfield():
    apron = mat('apron', '#8b86a0', .38, kind='stone', coat=.35, ao=0); joint = mat('joint', '#4b465f', .8, ao=0); tar = mat('tar', '#322d47', .3, coat=.45, vary=.12, ao=0); white = mat('paintwhite', '#f3eee4', .6, ao=0); yellow = mat('paintyellow', '#ffbe2e', .55, ao=0); red = mat('paintred', '#e0483f', .6, ao=0)
    bx(X0, X1 - .1, Y0, 19.7, -.08, -.03, joint, 0)
    x = X0
    while x < X1 - .2:
        y = 8.62
        while y < 19.6: bx(x + .02, min(x + 1.72, X1 - .12), y + .02, min(y + 1.72, 19.68), -.06, 0, apron, .012, seg=2); y += 1.74
        x += 1.74
    bx(X0, X1 - .1, 3.95, 8.6, -.07, .004, tar, .01)
    for a in (4.12, 8.36): bx(X0 + .2, X1 - .3, a - .03, a + .03, 0, .01, white, 0)
    a = 9.8
    while a < 34: bx(a, a + 1.1, 6.16, 6.32, 0, .011, white, 0); a += 1.9
    for k in range(8): bx(5.0, 6.9, 4.45 + k * .49, 4.72 + k * .49, 0, .011, white, 0)
    words('09', 8.1, 6.24, .012, 1.5, white, 'floor', .002, .03, turn=-pi / 2)
    e1 = mat('edgewhite', '#fff3cf', emit=7); e2 = mat('edgeblue', '#4aa8ff', emit=7); e3 = mat('edgegreen', '#3dffa0', emit=6)
    for a in np.arange(5.2, 35, 1.5):
        for y in (3.86, 8.52): cyl(.06, .09, a, y, 0, e1, .02, 16)
        cyl(.055, .09, a + .7, 9.1, 0, e2, .02, 16)
    # Stands: a yellow line leads each plane in, red corners keep everybody else out.
    for cx, y0, y1, hw in ((14.5, 8.9, 18.6, 1.0), (23.6, 8.9, 17.6, 1.0)):
        bx(cx - .05, cx + .05, y0, y1, 0, .009, yellow, 0); bx(cx - .6, cx + .6, y1 - .05, y1 + .06, 0, .009, yellow, 0)
    for x0, x1, y0, y1 in ((8.7, 20.0, 9.5, 19.3), (20.4, 27.1, 11.4, 19.0)):
        P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for (a, b), (c, d) in zip(P, P[1:] + P[:1]): bx(min(a, c) - .035, max(a, c) + .035, min(b, d) - .035, max(b, d) + .035, 0, .008, red, 0)

def planes():
    glass = mat('cockpit', '#10182c', .08, coat=.8, ao=0); cabin = mat('cabin', '#ffcf86', emit=2.2); metal = mat('alu', '#c9cbd8', .28, metal=.65, ao=0); dark = mat('fan', '#1a1a28', .5, ao=0); tyre = mat('tyre', '#1d1b26', .8, ao=0); cream = mat('cream', '#fff4e2', .24, coat=.7, ao=0); gold = mat('goldpaint', '#ffb63d', .3, coat=.5, ao=0)
    base = dict(body=cream, line=gold, glass=glass, light=cabin, metal=metal, dark=dark, tyre=tyre); coral = mat('coral', '#f0543f', .26, coat=.7, ao=0); teal = mat('teal', '#0f9b9b', .26, coat=.7, ao=0); vio = mat('violet', '#7a4bd0', .26, coat=.7, ao=0)
    o = PL.plane(dict(base, belly=coral, tail=coral), 10.4, 1.25, 1.95, span=5.3); PL.place(o, 14.5, 13.5)
    o = PL.plane(dict(base, belly=teal, tail=teal), 9, 1.12, 1.65, props=True, span=5); PL.place(o, 23.6, 14.2, 0, -.12, .74)
    o = PL.plane(dict(base, belly=vio, tail=vio), 9.4, 1.15, 1.8, span=4.6); PL.place(o, 32.4, 11.6, 0, pi / 2, .62)
    sun = mat('sunemblem', '#ffe08a', emit=.9)
    # The bridge from gate A1 to the door.
    rib = mat('bridge', '#d9d5e6', .4, coat=.3, ao=0); d = mat('ductdark', '#3a3850', .6, ao=0); g = mat('bridgeglass', '#ffd9a0', emit=1.1)
    for a in np.arange(16.1, 19.3, .2): bx(a, a + .17, 16.0, 17.5, 1.45, 3.05, rib, .03, seg=2)
    for a in np.arange(17.5, 19.6, .2): bx(17.85, 19.3, a, a + .17, 1.4, 3.1, rib, .03, seg=2)
    bx(16.4, 17.7, 17.5, 17.53, 2.0, 2.6, g, .01); bx(19.29, 19.33, 16.4, 19.3, 2.0, 2.6, g, .01); bx(15.75, 16.15, 15.95, 17.55, 1.3, 3.15, mat('bellows', '#2a2838', .9, ao=0), .08)
    cyl(.16, 1.45, 18.5, 16.8, 0, d, .02); bx(18.1, 18.9, 16.5, 17.1, 0, .3, coral, .08)

def ground_crew():
    q = random.Random(4); y_ = mat('vehyellow', '#ffb21f', .3, coat=.6, ao=0); w = mat('vehwhite', '#efeaf4', .3, coat=.5, ao=0); d = mat('vehdark', '#25222f', .7, ao=0); g = mat('carglass', '#0f1626', .1, ao=0); hd = mat('head', '#fff2cf', emit=6); r = mat('conered', '#ff5a2e', .5, ao=0); amb = mat('beacon', '#ff9a1f', emit=8)
    def wheels(x0, x1, y0, y1, s=.2):
        for x in (x0, x1):
            for y in (y0, y1): o = disc(s, .13, 0, 0, 0, d, .03, 28); o.matrix_world = T(x, -y + (.06 if y == y0 else -.0), s, rx=pi / 2)
    # The tug and its train of suitcases.
    x, y = 19.0, 11.0
    bx(x, x + 1.35, y, y + .8, .16, .5, y_, .09); bx(x + .55, x + 1.25, y + .08, y + .72, .5, .95, g, .1); bx(x + .5, x + 1.3, y + .04, y + .76, .93, 1.02, y_, .04); cyl(.06, .12, x + .9, y + .4, 1.02, amb, .03, 16); wheels(x + .3, x + 1.05, y + .02, y + .8)
    for k in range(3):
        a = x - 1.55 - k * 1.45; bx(a, a + 1.2, y + .04, y + .76, .22, .31, d, .03); wheels(a + .22, a + .98, y + .06, y + .76, .15); bx(a + 1.2, a + 1.46, y + .37, y + .43, .24, .28, d, 0)
        for i in range(5): c = q.choice(('#c8443c', '#2f7f86', '#e0a13a', '#5a4b9c', '#a5643a', '#d9d0c0')); u = a + .06 + (i % 3) * .38; v = y + .1 + (i % 2) * .3; bx(u, u + .32, v, v + .27, .31 + .3 * (i // 3), .31 + .3 * (i // 3) + q.uniform(.2, .3), mat('case' + c, c, .45, coat=.3, ao=0), .05, seg=3)
    # Fuel truck.
    x, y = 10.2, 16.9
    bx(x, x + .75, y, y + 1.0, .2, 1.15, mat('coral', '#f0543f', .26, coat=.7, ao=0), .12); bx(x - .02, x + .25, y + .1, y + .9, .65, 1.05, g, .06); bx(x + .75, x + 2.6, y + .05, y + .95, .22, .34, d, .02); wheels(x + .35, x + 2.1, y, y + 1.0, .23)
    o = lathe([(.02, 0), (.3, .02), (.42, .12), (.42, 1.6), (.3, 1.7), (.02, 1.72)], 0, 0, 0, w, 40); o.matrix_world = T(x + .85, -y - .5, .76, ry=pi / 2)
    for a in (x + 1.2, x + 2.1): o = lathe([(.43, 0), (.45, .02), (.45, .08), (.43, .1)], 0, 0, 0, y_, 40, cap=False); o.matrix_world = T(a, -y - .5, .76, ry=pi / 2)
    # Cones, and tall lamps over the apron.
    for x, y in ((9.2, 14.6), (9.2, 12.6), (19.8, 14.6), (19.8, 15.6), (20.8, 16.6), (26.9, 15.4), (26.9, 13.2)): lathe([(.17, 0), (.17, .03), (.11, .035), (.02, .4)], x, -y, 0, r, 20); lathe([(.085, .14), (.06, .24)], x, -y, 0, w, 20)
    pole = mat('pole', '#4a4663', .4, metal=.5, ao=0)
    for x, y in ((9.0, 9.2), (20.6, 9.5), (28.4, 9.5)):
        rod((x, y, 0), (x, y, 4.2), .06, pole); bx(x - .5, x + .5, y - .06, y + .12, 4.15, 4.4, pole, .03)
        for k in (-.33, 0, .33): bx(x + k - .13, x + k + .13, y + .1, y + .15, 4.19, 4.36, hd, .01)
        area((x, y, 4.2), (x + 1.5, y + 4, 0), .9, .5, 60, '#ffe2b0')

def control_tower():
    x, y = 6.5, 17.2; con = mat('towerwhite', '#ece4ef', .45, coat=.25, bump=.1, ao=0); t = mat('towerband', '#f0543f', .35, coat=.4, ao=0); g = facade('towerglass', '#2b3658', '#173458', 1.0, .5, 3, .06, .02, ('#ffd08a', '#ffe3b0', '#ffc27a'), .95, round_=1.45); d = mat('ductdark', '#3a3850', .6, ao=0)
    lathe([(1.35, 0), (1.35, .5), (1.05, .6), (.72, 1.6), (.6, 3.4), (.66, 5.0), (1.0, 5.7), (1.42, 6.1), (1.5, 6.2), (1.5, 6.4)], x, -y, 0, con, 72); lathe([(.655, 0), (.63, .5)], x, -y, 2.6, t, 72, cap=False); lathe([(.63, 0), (.65, .3)], x, -y, 4.2, t, 72, cap=False)
    lathe([(1.18, 0), (1.42, 1.0)], x, -y, 6.4, g, 72); cyl(1.62, .16, x, y, 7.4, con, .06, 72); cyl(1.2, .14, x, y, 7.56, t, .05, 72)
    for i in range(16): a = i * pi / 8; rod((x + 1.2 * math.cos(a), y + 1.2 * math.sin(a), 6.4), (x + 1.45 * math.cos(a), y + 1.45 * math.sin(a), 7.42), .03, con)
    lathe([(1.62, 0), (1.64, .02), (1.64, .05), (1.62, .07)], x, -y, 6.4, mat('decklight', '#ffb765', emit=3), 72, cap=False)
    rod((x, y, 7.7), (x, y, 9.1), .03, d); ball(.07, x, -y, 9.15, mat('redlamp', '#ff3b3b', emit=5)); ball(.34, x - .55, -y + .3, 7.98, con)
    o = lathe([(.05, 0), (.26, .06), (.42, .2), (.44, .2), (.3, .02), (.05, -.05)], 0, 0, 0, con, 40); o.matrix_world = T(x + .5, -y - .3, 8.05, rx=.9, ry=.5)
    for i in range(4): bx(x + 1.28, x + 1.37, y - .6 + i * .34, y - .4 + i * .34, .1, .42, mat('halo', '#ff9f45', emit=1.15), .02)

# ---------------------------------------------------------------- the terminal
def terminal():
    cream_ = mat('terrazzo', '#e6d6c0', .16, kind='stone', coat=.55, ao=0); alt = mat('terrazzo2', '#d6bfa2', .16, kind='stone', coat=.55, ao=0); brass = mat('brass', '#d39a48', .28, metal=.85, ao=0); teal = mat('carpet', '#12555c', .95, bump=.8, scale=120, vary=.16, sheen=.3, ao=0); teal2 = mat('carpet2', '#e0694a', .95, bump=.8, scale=120, vary=.12, ao=0); dark = mat('termdark', '#2a2236', .5, ao=0); glow_ = mat('strip', '#ffcd8a', emit=3); wal = mat('walnut', '#6b4028', .36, kind='wood', coat=.3, ao=0)
    x0, x1 = 8.5, 26.5
    # Hall floor: big polished slabs with brass between them.
    bx(x0, x1, 19.5, 29.5, -.05, -.012, brass, 0)
    for y in range(24, 30):
        for x in range(9, 27):
            if (x - 9) % 2 == 0 and (y - 24) % 2 == 0: bx(x - .488, min(x + 1.488, x1), y - .488, y + 1.488, -.04, 0, alt if ((x - 9) // 2 + (y - 24) // 2) % 2 else cream_, .01, seg=2)
    yel = mat('wayyellow', '#ffb21f', .5, ao=0)
    bx(17.93, 18.07, 24.5, 29.5, 0, .006, yel, 0)
    # The gate floor, one step up: carpet with bright bands, stairs in the middle.
    bx(x0, x1, 19.5, 23.5, 0, UP - .03, dark, .01); bx(x0, x1, 19.5, 23.5, UP - .04, UP - .005, teal, 0)
    bx(x0, x1, 22.7, 23.5, UP - .02, UP, cream_, .01)
    for a, b in ((21.95, 22.05), (22.18, 22.23)): bx(x0, x1, a, b, UP - .02, UP, teal2, 0)
    for c in (12.5, 22.5):
        P = [(1.5 * math.cos(i * pi / 24), .72 * math.sin(i * pi / 24)) for i in range(48)]; 
        for s in (1, .72, .44): ringline([(a * s, b * s) for a, b in P], .022, yel, c, -20.95, UP)
    bx(x0, x1, 23.44, 23.53, UP - .1, UP + .004, brass, .015); bx(x0, x1, 23.5, 23.53, UP - .2, UP - .15, glow_, 0)
    for a, b in ((x0, 16.5), (19.5, x1)):
        k = a
        while k < b - .1: bx(k + .03, min(k + .47, b), 23.48, 23.53, .1, UP - .24, wal, .012, seg=2); k += .5
    for s0, s1 in ((16.5, 19.5),):
        for k in range(3): bx(s0, s1, 23.5, 24.4 - k * .29, UP * k / 4, UP * (k + 1) / 4, cream_, .015, seg=2); bx(s0 + .05, s1 - .05, 24.4 - k * .29, 24.41 - k * .29, UP * (k + 1) / 4 - .045, UP * (k + 1) / 4 - .02, glow_, 0)
    # The window to the airfield: slim white frames, a deep beam with light under it.
    g = glassy('pane', '#9fc9e8', .86); fr = mat('framewhite', '#f1e9ee', .35, coat=.4, ao=0); top = 4.6
    bx(x0, x1, 19.42, 19.6, -.05, UP + .28, fr, .03); bx(x0, x1, 19.47, 19.5, UP + .28, top, g, 0)
    n = 12
    for k in range(n + 1): a = x0 + (x1 - x0) * k / n; bx(a - .045, a + .045, 19.38, 19.62, UP + .2, top, fr, .02, seg=2)
    bx(x0, x1, 19.42, 19.58, 2.95, 3.03, fr, .015); bx(x0 - .5, x1 + .12, 19.3, 19.72, top, top + .42, fr, .05); bx(x0, x1, 19.7, 19.735, top + .04, top + .09, glow_, 0)
    # Three trees of steel carry the beam.
    for c in (11.5, 17.5, 23.5):
        rod((c, 19.72, UP), (c, 19.72, 3.1), .075, fr); lathe([(.2, 0), (.2, .05), (.1, .16)], c, -19.72, UP, fr, 32)
        for e in (-1.4, -.6, .6, 1.4): P = curve([(c, -19.72, 3.0), (c + e * .3, -19.72, 3.7), (c + e, -19.72, top + .02)], 12); tube(P, .05, fr, res=3)
    words('SKYLINE  AIRPORT', 21.5, 19.75, top + .78, .74, mat('signcoral', '#ffcf7a', emit=1.5), 'right', .05, .02); bx(17.0, 26.0, 19.52, 19.7, top + .36, top + 1.2, dark, .06); ringline(outline(8.9, .76, .06, 4), .02, brass, 21.5, -19.71, top + .78, rx=pi / 2) 
    for a in np.arange(17.4, 25.7, 1.0): rod((a, 19.6, top + .3), (a, 19.6, top + .5), .02, dark)
    def gate(x, s): bx(x - .75, x + .75, 19.6, 19.78, 3.08, 3.72, dark, .06); words(s, x - .3, 19.8, 3.4, .5, mat('gateyellow', '#ffc23a', emit=2.4)); bx(x + .22, x + .62, 19.78, 19.8, 3.2, 3.6, mat('gateyellow', '#ffc23a', emit=2.4), .04); words('^', x + .42, 19.82, 3.3, .6, dark)
    gate(18.55, 'A1'); gate(25.0, 'A2')
    # The door to the bridge.
    bx(17.85, 19.25, 19.5, 19.66, UP, 2.95, wal, .02); bx(18.0, 18.53, 19.66, 19.69, UP, 2.8, mat('doorlit', '#ffdca4', emit=1.2), .01); bx(18.57, 19.1, 19.66, 19.69, UP, 2.8, mat('doorlit', '#ffdca4', emit=1.2), .01)
    # The left wall: walnut ribs, the big board, clocks of the world.
    wall = mat('leftwall', '#23404a', .7, bump=.15, ao=0); bx(8.1, 8.42, 19.3, 29.5, -.05, top, wall, .03); y = 19.75
    while y < 29.4:
        lo = UP if y < 23.5 else 0; bx(8.4, 8.5, y, y + .1, lo + .25, top - .1, wal, .012, seg=2); y += .2
    bx(8.38, 8.56, 19.5, 23.5, UP, UP + .24, fr, .02); bx(8.38, 8.56, 23.5, 29.5, 0, .24, fr, .02); bx(8.0, 8.62, 19.7, 29.62, top, top + .416, fr, .03); bx(8.6, 8.63, 19.6, 29.5, top + .04, top + .09, glow_, 0)
    bx(8.45, 8.72, 24.2, 29.0, 1.35, 4.2, mat('boardblack', '#0f1220', .3, coat=.6, ao=0), .07); ringline(outline(4.7, 2.75, .08, 4), .025, brass, 8.73, -26.6, 2.775, rx=pi / 2, rz=pi / 2)
    a1 = mat('ledamber', '#ffb13b', emit=2.4); a2 = mat('ledwhite', '#e9f2ff', emit=1.8); a3 = mat('ledgreen', '#56e39a', emit=2.2)
    words('DEPARTURES', 8.74, 28.75, 3.85, .36, a1, 'left', .004, .02, 'LEFT')
    for i, (t, c, s) in enumerate((('19:05', 'CORAL BAY', 'A1'), ('19:20', 'MOONPORT', 'A2'), ('19:40', 'PINE HILLS', 'A1'), ('20:10', 'SUNSTONE', 'B4'), ('20:35', 'FROST LAKE', 'B2'))):
        z = 3.33 - i * .4; bx(8.72, 8.735, 24.4, 28.8, z - .17, z + .17, mat('boardrow', '#1c2238', .4, ao=0), .01); words(t, 8.745, 28.72, z, .25, a1, 'left', .003, .02, 'LEFT'); words(c, 8.745, 27.72, z, .25, a2, 'left', .003, .02, 'LEFT'); words(s, 8.745, 25.35, z, .25, a1, 'left', .003, .02, 'LEFT'); o = disc(.07, .01, 0, 0, 0, a3 if i < 2 else a1, .002, 20); o.matrix_world = T(8.74, -24.62, z, ry=pi / 2)
    face = mat('clockface', '#fff4dd', emit=.8)
    for i, a in enumerate((20.35, 21.35, 22.35)):
        o = disc(.4, .1, 0, 0, 0, brass, .03, 56); o.matrix_world = T(8.48, -a, 3.35, ry=pi / 2); o = disc(.34, .02, 0, 0, 0, face, .005, 56); o.matrix_world = T(8.575, -a, 3.35, ry=pi / 2)
        for ang, L, r in ((1.1 + i * 2.1, .17, .024), (2.6, .27, .016)): tube([(8.605, -a, 3.35), (8.605, -a + L * math.sin(ang), 3.35 + L * math.cos(ang))], r, dark, res=2)
    for a in (10.5, 14, 20, 23.5): lamp(a, 21.2, 3.9, 34, '#ffdca8', .4)
    for a in (11, 15.5, 20.5, 24.5): lamp(a, 26.8, 4.2, 40, '#ffe0b4', .5)

# ---------------------------------------------------------------- street, square and the houses beside it
def street():
    tar = mat('streetdeck', '#3a3450', .24, coat=.55, vary=.12, ao=0); white = mat('paintwhite', '#f3eee4', .6, ao=0); yel = mat('paintyellow', '#ffbe2e', .55, ao=0); walk = mat('sidewalk', '#b9aebc', .42, kind='stone', coat=.3, ao=0); walk2 = mat('sidewalk2', '#9a8ca6', .42, kind='stone', coat=.3, ao=0); joint = mat('joint', '#4b465f', .8, ao=0); brass = mat('brass', '#d39a48', .28, metal=.85, ao=0); pink = mat('plazapink', '#d98d76', .4, kind='stone', coat=.35, ao=0); cr = mat('plazacream', '#ecd9bf', .35, kind='stone', coat=.4, ao=0); deep = mat('plazadeep', '#6b4a6e', .35, kind='stone', coat=.4, ao=0)
    bx(X0, 26.5, 29.5, 34.5, -.06, -.03, joint, 0); bx(X0, 26.5, 30.52, 34.5, -.05, 0, tar, .01)
    for x in range(5, 27):
        bx(x - .49, x + .49, 29.51, 30.38, -.05, 0, walk if x % 2 else walk2, .012, seg=2)
    bx(X0, 26.5, 30.39, 30.52, -.05, .02, yel, .01)
    for a in np.arange(5.4, 21, 1.5): bx(a, a + .8, 32.52, 32.6, 0, .007, white, 0)
    for k in range(6): bx(22.0, 24.6, 30.75 + k * .62, 31.1 + k * .62, 0, .007, white, 0)
    words('TAXI', 11.2, 33.6, .008, .8, yel, 'floor', .001, .02); words('BUS', 18.4, 33.6, .008, .8, white, 'floor', .001, .02)
    # The square: rings of stone round the globe.
    bx(26.5, 35.5, 19.5, 34.5, -.06, -.035, joint, 0); cx, cy = 31., 27.
    for y in range(20, 35):
        for x in range(27, 36):
            r = math.hypot(x - cx, y - cy); bx(x - .488, x + .488, y - .488, y + .488, -.05, 0, deep if 3.1 < r < 4.1 else cr if r < 3.1 else (walk if (x + y) % 2 else pink), .012, seg=2)
    for r in (2.35, 4.35): lathe([(r, 0), (r + .07, 0), (r + .07, .012), (r, .012)], cx, -cy, 0, brass, 128, cap=False)
    # A garden strip and a metro entrance where the street leaves the deck.
    q = random.Random(9); st = mat('decklight', '#ffb765', emit=3); hedge = mat('hedge', '#2f7a4c', .85, bump=.9, scale=26, vary=.25, ao=0); pot = mat('planter', '#4a3f63', .5, coat=.3, ao=0)
    grass = mat('lawn', '#3f8a4f', .95, bump=.9, scale=60, vary=.25, ao=0); bx(X0 + .1, 8.0, 19.8, 29.4, -.04, .1, pot, .04); bx(X0 + .22, 7.88, 19.95, 29.28, .06, .13, grass, .03)
    for y in (21.2, 24.0, 27.2): palm_tree(6.9 + q.uniform(-.3, .2), y, .1, q.uniform(2.6, 3.4), q, 1.35)
    for y in (20.6, 22.6, 25.6, 28.4): lit_tree(5.6, y, .1, q, .46, (('#e2679a', '#ff9fc0'), ('#d9582f', '#ffb04a'))[int(y) % 2])
    for _ in range(26): r = q.uniform(.1, .2); ball(r, q.uniform(5, 7.7), -q.uniform(20.2, 29), .13 + r * .5, mat('bush%d' % q.randrange(3), q.choice(('#3f8f5a', '#e2679a', '#5fae55')), .8, bump=.6, scale=20, ao=0))
    d = mat('termdark', '#2a2236', .5, ao=0); vio = mat('metroviolet', '#8f62ff', emit=2.6); w = mat('framewhite', '#f1e9ee', .35, coat=.4, ao=0)
    bx(5.0, 7.6, 31.0, 34.1, 0, .12, pot, .03); bx(5.05, 5.3, 31.1, 34.0, .1, 2.5, d, .05); bx(5.05, 7.4, 31.1, 31.3, .1, 2.5, glassy('pane', '#9fc9e8', .86), .02); bx(4.9, 7.7, 30.9, 34.2, 2.5, 2.75, w, .08); bx(7.68, 7.72, 31.0, 34.1, 2.58, 2.67, vio, 0)
    for k in range(6): bx(5.4 + k * .33, 5.75 + k * .33, 31.4, 33.8, -.5 + k * .11, -.38 + k * .11, w, .01)
    neon('METRO', 7.78, 32.55, 3.12, .56, '#a884ff', 'left'); lamp(6.4, 32.5, 2.2, 14, '#c9a8ff')

def houses():
    """The end of the street: a café, a bookshop and a hotel, cut like slices of cake."""
    y1 = 19.5; q = random.Random(3); w = mat('framewhite', '#f1e9ee', .35, coat=.4, ao=0); d = mat('termdark', '#2a2236', .5, ao=0); brass = mat('brass', '#d39a48', .28, metal=.85, ao=0); lit = mat('shoplight', '#ffd596', emit=1.7); wal = mat('walnut', '#6b4028', .36, kind='wood', coat=.3, ao=0)
    def awning(x0, x1, z, c1, c2):
        n = int((x1 - x0) / .24); s = (x1 - x0) / n
        for k in range(n):
            m = mat('awn' + (c1 if k % 2 else c2), c1 if k % 2 else c2, .7, ao=0); a = x0 + k * s
            solid = mesh([(a, -y1 + .02, z + .42), (a + s, -y1 + .02, z + .42), (a + s, -y1 - .72, z + .06), (a, -y1 - .72, z + .06), (a, -y1 + .02, z + .36), (a + s, -y1 + .02, z + .36), (a + s, -y1 - .72, z - .1), (a, -y1 - .72, z - .1)], [(0, 3, 2, 1), (4, 5, 6, 7), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)]); add(solid, m, smooth=False)
    def shop(x0, x1, h, wall, name, neonc, c1, c2, size, up=None):
        m = mat('wall' + wall, wall, .7, bump=.2, ao=0); bx(x0, x1, 16.4, y1 - .3, 0, h, m, .03); bx(x0, x1, y1 - .32, y1 - .02, 0, .42, d, .02)
        n = max(2, round((x1 - x0) / 1.05))
        for k in range(n):
            a = x0 + .14 + (x1 - x0 - .28) * k / n; b = x0 + .14 + (x1 - x0 - .28) * (k + 1) / n - .1
            if k == n - 1: bx(a, b, y1 - .3, y1 - .08, .02, 1.95, wal, .02); bx(a + .13, b - .13, y1 - .08, y1 - .06, .5, 1.75, lit, .01); ball(.035, a + .1, -y1 + .02, .95, brass)
            else:
                bx(a, b, y1 - .3, y1 - .24, .45, 1.95, lit, .01)
                for i in range(5): c = q.choice(('#c8443c', '#2f7f86', '#e0a13a', '#5a4b9c', '#7a4a33')); u = a + .05 + i * (b - a - .1) / 5; bx(u, u + .1, y1 - .24, y1 - .14, .47, .47 + q.uniform(.2, .55), mat('goods' + c, c, .5, ao=0), .02, seg=2)
                bx(a, b, y1 - .24, y1 - .12, 1.05, 1.09, wal, 0)
            bx(b, b + .1, y1 - .32, y1 - .02, 0, 2.05, w, .02)
        bx(x0, x1, y1 - .34, y1 + .02, 1.98, 2.12, w, .03); awning(x0 + .1, x1 - .1, 2.05, c1, c2); neon(name, (x0 + x1) / 2, y1 - .08, 2.98, size, neonc)
        bx(x0 - .05, x1 + .05, 16.3, y1 - .2, h, h + .16, w, .04); lamp((x0 + x1) / 2, y1 + .7, 1.5, 16)
    shop(27.2, 30.0, 3.5, '#a8503f', 'CAFE', '#ffb03a', '#f3ead8', '#d9483b', .56); shop(30.1, 32.7, 4.3, '#2f6470', 'BOOKS', '#5be3d0', '#f3ead8', '#2f8f7d', .46)
    roof_things(27.3, 29.8, 16.5, 19, 3.66, q, 3); water_tank(28.0, 17.6, 3.66, 1.3)
    bx(30.2, 32.6, 16.5, 19.1, 4.46, 4.5, mat('lawn', '#3f8a4f', .95, vary=.25, ao=0), .01); lit_tree(30.9, 18.2, 4.48, q, .4); lit_tree(32.0, 17.4, 4.48, q, .4, ('#d9582f', '#ffb04a'))
    # The hotel: tall, at the very edge, with balconies.
    f = facade('hotel', '#e3b79a', '#3a3358', .62, .5, .74, .2, .2, power=1.6); x0, x1 = 32.8, 35.5; h = 8.3
    bx(x0, x1, 16.3, y1 - .25, 0, h, f, .06); 
    for k in range(3, 11):
        z = k * .74 + .06
        if z > h - .3: break
        for i in range(3): a = x0 + .12 + i * .86; bx(a, a + .74, y1 - .28, y1 + .02, z, z + .06, w, .015, seg=2); ringline(outline(.74, .3, .03, 2), .012, brass, a + .37, -(y1 - .13), z + .26)
        if (k * 7) % 3: r = .1; ball(r, x0 + .5 + (k % 3) * .86, -(y1 - .1), z + .14, mat('bush1', '#e2679a', .8, ao=0))
    bx(x0 - .08, x1 + .08, 16.2, y1 - .15, h, h + .2, w, .05); bx(x0 - .1, x1 + .1, 16.2, y1 - .1, h - .16, h - .11, mat('halo', '#ff9f45', emit=1.15), 0)
    bx(x0, x1, y1 - .3, y1 - .02, 0, 1.95, wal, .02); bx(x0 + .7, x1 - .7, y1 - .02, y1, .03, 1.75, lit, .02); bx((x0 + x1) / 2 - .02, (x0 + x1) / 2 + .02, y1 - .01, y1 + .02, .03, 1.75, brass, 0); bx(x0 + .3, x1 - .3, y1 - .3, y1 + .9, 1.98, 2.18, mat('coral', '#f0543f', .26, coat=.7, ao=0), .06); bx(x0 + .34, x1 - .34, y1 + .9, y1 + .92, 2.05, 2.1, lit, 0)
    lamp((x0 + x1) / 2, y1 + .5, 1.6, 18)
    bx(x0 + .25, x1 - .25, y1 - .3, y1 - .16, h + .2, h + 1.02, d, .05)
    for i, c in enumerate('HOTEL'): words(c, (x0 + x1) / 2 - .84 + i * .42, y1 - .12, h + .62, .62, mat('neon#ff5f9e', '#ff5f9e', emit=1.45), 'right', .05, .02)

def blimp():
    c = mat('blimp', '#fff4e2', .35, coat=.5, ao=0); r = mat('coral', '#f0543f', .26, coat=.7, ao=0); q = 1.75; P = [(max(.01, .82 * math.sin(pi * t) * (1 + .12 * math.cos(pi * t + pi))), -q * math.cos(pi * t)) for t in np.linspace(.0, 1, 40)]
    o = lathe(P, 0, 0, 0, c, 56, cap=False); A = T(9.6, -4.4, 8.7, ry=pi / 2); o.matrix_world = A; o = lathe([(p + .012, z) for p, z in P[14:26]], 0, 0, 0, r, 56, cap=False); o.matrix_world = A
    bx(9.0, 10.1, 4.2, 4.6, 7.62, 7.9, r, .08); bx(9.1, 10.0, 4.59, 4.61, 7.73, 7.84, mat('cabin', '#ffcf86', emit=2.2), 0)
    for a in (0, pi / 2, pi, 1.5 * pi): o = extrude([(-1.72, .1), (-1.05, .5), (-1.45, .9), (-1.9, .9)][::-1], .05, 0, 0, 0, r, .015); o.matrix_world = T(9.6, -4.4, 8.7) @ T(rx=a) @ T(0, .025, 0, rx=pi / 2)

def make():
    s = bpy.context.scene.render; pc = os.environ.get('PCT'); bd = os.environ.get('CROP')
    if pc: s.resolution_percentage = int(pc)
    if bd: s.use_border = True; s.border_min_x, s.border_max_x, s.border_min_y, s.border_max_y = map(float, bd.split(','))
    sky_wall(); city(); deck(); airfield(); planes(); ground_crew(); control_tower(); terminal(); street(); houses(); blimp()
    # Evening light: a low warm sun from the left, blue air from the right.
    sky('#8f86d6', .62)
    def sun(d, power, color, soft):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = power; l.color = lin(color)[:3]; l.angle = soft; o = bpy.data.objects.new('s', l); o.rotation_euler = Vector((d[0], -d[1], d[2])).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o)
    sun((.75, -.62, -.62), 2.5, '#ffb27a', .06)
    sun((-.8, -.1, -.7), .75, '#a9b4ff', .3)
