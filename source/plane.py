"""One aeroplane, drawn from a few settings. Its nose looks towards -Y. Used by the painted airfield and by the jet that flies over."""
from kit import *
from parts import curve

def solid(v, f, m, smooth=True, sharp=.6):
    o = mesh(v, f); add(o, m, smooth=smooth)
    if smooth: o.data.set_sharp_from_angle(angle=sharp)
    return o

def wing(root, tip, m, n=9):
    """root, tip: (x, y front, y back, z, thickness). A flat drop-shaped section at both ends."""
    v = []
    for x, a, b, z, t in (root, tip):
        top = [(x, a + (b - a) * q, z + t * 1.9 * (math.sqrt(q) - q) * 1.1) for q in np.linspace(0, 1, n)]
        low = [(x, a + (b - a) * q, z - t * .8 * (math.sqrt(q) - q)) for q in np.linspace(1, 0, n)][1:-1]
        v += top + low
    k = len(v) // 2
    f = [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [tuple(range(k - 1, -1, -1)), tuple(range(k, 2 * k))]
    if tip[0] < root[0]: f = [g[::-1] for g in f]
    return solid(v, f, m)

def fin(root, tip, m, n=9):
    """An upright wing. root, tip: (z, y front, y back, thickness)."""
    v = []
    for z, a, b, t in (root, tip):
        s = [(t * 1.9 * (math.sqrt(q) - q), a + (b - a) * q, z) for q in np.linspace(0, 1, n)]
        v += s + [(-x, y, z) for x, y, z in s[::-1][1:-1]]
    k = len(v) // 2
    return solid(v, [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)] + [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))], m)

def plane(C, L=10., wide=1.15, up=1.8, props=False, gear=True, fine=1., span=5.4):
    """C: materials body, belly, tail, line, glass, light, metal, dark, tyre."""
    n0 = len(Item.cur.objs); y0 = -L / 2; K = int(56 * fine); W = wide; q = L / 10
    S = [(0, .03, -.12), (.12, .33, -.11), (.4, .62, -.07), (.85, .86, -.03), (1.5, 1.05, 0), (2.4, 1.15, 0), (4.4, 1.15, 0), (6.4, 1.15, 0), (7.4, 1.03, .1), (8.4, .76, .32), (9.3, .44, .56), (9.9, .2, .72), (10, .06, .75)]
    S = [(t * q, max(.02, r) * W / 1.15, z * W / 1.15) for t, r, z in curve(S, int(9 * fine) + 1)]
    v = []; f = []; mi = []
    for t, r, z in S: v += [(r * math.cos(2 * pi * i / K), y0 + t, up + z + r * math.sin(2 * pi * i / K)) for i in range(K)]
    for j in range(len(S) - 1):
        t = (S[j][0] + S[j + 1][0]) / 2 / q
        for i in range(K):
            a = 2 * pi * (i + .5) / K; s, c = math.sin(a), abs(math.cos(a))
            f.append((j * K + i, (j + 1) * K + i, (j + 1) * K + (i + 1) % K, j * K + (i + 1) % K))
            mi.append(4 if .46 < t < 1.0 and .38 < s < .93 and c > .06 else 2 if t + s * .9 > 8.1 else 1 if s < -.42 else 3 if s < -.28 else 0)
    f = [g[::-1] for g in f]
    f += [tuple(range((len(S) - 1) * K, len(S) * K)), tuple(range(K))[::-1]]; mi += [2, 0]
    o = mesh(v, f); add(o)
    for m in (C['body'], C['belly'], C['tail'], C['line'], C['glass']): o.data.materials.append(m)
    o.data.polygons.foreach_set('material_index', mi); o.data.shade_smooth()
    t = 2.0
    while t < 7.3:                                   # a row of windows, a door at the front
        for s in (-1, 1):
            if t > 2.5: box(.05, .17 * q, .27 * W, s * W * .985, y0 + t * q, up + .12 * W, C['light'], .07 if fine >= 1 else .0, 3)
        t += .36
    for s in (-1, 1):
        box(.05, .5 * q, 1.0 * W, s * W * .972, y0 + 2.05 * q, up - .32 * W, C['line'], .02, 2); box(.055, .42 * q, .92 * W, s * W * .975, y0 + 2.05 * q, up - .28 * W, C['body'], .02, 2)
        box(.07, .16 * q, .2 * W, s * W * .975, y0 + 2.05 * q, up + .22 * W, C['glass'], .03, 2)
        wz = up + (.75 if props else -.5) * W; x1 = span
        wing((s * .5 * W, y0 + (3.7 if not props else 4.1) * q, y0 + 6.3 * q, wz, .3), (s * x1, y0 + (6.3 if not props else 4.7) * q, y0 + (7.2 if not props else 5.7) * q, wz + (.55 if not props else .12), .13), C['metal'] if not props else C['body'])
        if not props: wing((s * x1, y0 + 6.3 * q, y0 + 7.2 * q, wz + .55, .13), (s * (x1 + .22), y0 + 6.95 * q, y0 + 7.4 * q, wz + 1.35, .08), C['tail'])
        z0 = up + .42 * W
        wing((s * .25, y0 + 8.5 * q, y0 + 9.75 * q, z0, .16), (s * 2.0 * q, y0 + 9.4 * q, y0 + 10.1 * q, z0 + .22, .08), C['tail'])
        ex = s * span * .43; ey = y0 + (3.75 if not props else 3.3) * q; ez = wz + (-.36 if not props else -.02); r = .5 * W if not props else .32 * W
        def turn(P, m, seg=int(40 * fine)):          # a lathe lying along the plane
            o = lathe(P, 0, 0, 0, m, seg); o.matrix_world = Item.cur.m @ T(ex, ey, ez, rx=-pi / 2); return o
        turn([(r * .8, 0), (r * .96, -.05), (r * 1.04, .05), (r * 1.0, .16)], C['metal'])
        turn([(r * 1.0, .14), (r * 1.06, .6), (r * .98, 1.3), (r * .7, 2.0 * q), (r * .45, 2.05 * q)], C['belly'])
        turn([(r * .84, .06), (r * .8, .07)], C['dark']); turn([(.01, -.1), (r * .12, -.02), (r * .24, .1)], C['line'])
        if not props:
            box(.12, 1.5 * q, .5, ex, ey + 1.2 * q, ez + r * .75, C['body'], .04)
            for i in range(14): a = pi * 2 * i / 14; o = box(.03, .02, r * .55, 0, 0, 0, C['metal'], 0); o.matrix_world = Item.cur.m @ T(ex, ey + .055, ez) @ T(ry=a) @ T(0, 0, r * .5, rz=.7)
        else:
            for i in range(4): a = pi / 2 * i + .5; o = box(.13, .035, 1.0, 0, 0, 0, C['dark'], .015); o.matrix_world = Item.cur.m @ T(ex, ey - .05, ez) @ T(ry=a) @ T(0, 0, .55, rz=.5)
        if gear:
            box(.13, .13, up - .5, s * .95 * W, y0 + 5.7 * q, .3, C['metal'], .03)
            for a in (-.27, .27):
                for b in (-.14, .14): o = disc(.29, .2, 0, 0, 0, C['tyre'], .06, 32); o.matrix_world = Item.cur.m @ T(s * .95 * W + b - .1, y0 + 5.7 * q + a, .29, ry=pi / 2)
    fin((up + .55 * W, y0 + 7.7 * q, y0 + 9.9 * q, .2), (up + (3.3 if not props else 2.9) * W, y0 + 9.55 * q, y0 + 10.5 * q, .09), C['tail'])
    fin((up + 1.55 * W, y0 + 8.62 * q, y0 + 10.13 * q, .19), (up + 1.85 * W, y0 + 8.8 * q, y0 + 10.2 * q, .18), C['line'])
    if gear:
        box(.12, .12, up - .7, 0, y0 + 1.55 * q, .25, C['metal'], .03)
        for b in (-.13, .13): o = disc(.24, .16, 0, 0, 0, C['tyre'], .05, 32); o.matrix_world = Item.cur.m @ T(b - .08, y0 + 1.55 * q, .24, ry=pi / 2)
    return Item.cur.objs[n0:]

def place(objs, x, y, z=0, turn=0, size=1):
    """Moves finished parts together. x, y in tiles."""
    G = Item.cur.m @ T(x, -y, z, 0, 0, turn) @ Matrix.Scale(size, 4) @ Item.cur.m.inverted()
    for o in objs: o.matrix_world = G @ o.matrix_world
