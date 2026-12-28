"""The furniture of the airport and the jet that flies over. loaded.py run source/models.py [names]"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(HERE, '..')
sys.path[:0] = [HERE, os.path.join(P, 'plugins/loaded-creator/skills/furniture/workshop')]
import bpy, random
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit
from kit import *
import plane as PL

def m(n, c, r=.4, metal=0, emit=0): return mat(n, c, r, metal, emit=emit, ao=0)
def pal():
    return dict(ink=m('ink', '#2a2440', .45), coral=m('coral', '#ee5540', .35), teal=m('teal', '#148a8c', .4), cream=m('cream', '#f7ead6', .3), brass=m('brass', '#d99c43', .28, .7), chrome=m('chrome', '#b9bccb', .28, .6), walnut=m('walnut', '#7a472c', .45), tyre=m('tyre', '#211f2b', .8), lit=m('lit', '#ffd68f', .4, 0, 1.2), scr=m('scr', '#5fe0d6', .3, 0, .9), glass=m('glass', '#1b2742', .1), amber=m('amber', '#ffb62e', .35), red=m('red', '#ff4a3a', .4, 0, 1), green=m('green', '#3f9a57', .7), marble=m('marble', '#efe3dc', .2))
def oval_(L, W, n=20):
    r = W / 2; return [(L / 2 - r + r * math.cos(a), r * math.sin(a)) for a in np.linspace(-pi / 2, pi / 2, n)] + [(-L / 2 + r + r * math.cos(a), r * math.sin(a)) for a in np.linspace(pi / 2, 1.5 * pi, n)]
def suitcase(x, y, z, w, d, h, c, C, rz=0, up=True):
    b = m('case' + c, c, .42); box(w, d, h, x, y, z, b, .06, 3, rz=rz)
    for s in (-.28, .28): o = box(.035, d + .02, h + .015, 0, 0, 0, C['brass'], .01, 1); o.matrix_world = T(x, y, z + h / 2, rz=rz) @ T(s * w, 0, 0)
    P_ = [(-.09, 0, 0), (-.09, 0, .07), (.09, 0, .07), (.09, 0, 0)]; tube(P_, .016, C['ink'], mw=T(x, y, z + h, rz=rz), res=2)

def gateseat(C):
    box(2.8, .1, .1, 0, .05, .24, C['chrome'], .03)
    for x in (-1.05, 1.05):
        box(.12, .12, .24, x, .05, .03, C['chrome'], .02); box(.12, .74, .06, x, .02, 0, C['ink'], .025)
    for i in (-1, 0, 1):
        c, d = (C['coral'], C['cream']) if i else (C['teal'], C['cream'])
        pad(.86, .78, .17, .12, i * .95, -.03, .42, c, crown=.03, rings=9, piping=d); pad(.86, .66, .15, .13, i * .95, .36, .79, c, crown=.03, rings=9, piping=d, grooves=(-.2, .0, .2), rx=pi / 2 - .16)
    for x in (-1.45, 1.45):
        box(.07, .62, .07, x, .0, .64, C['walnut'], .025); box(.06, .07, .42, x, -.22, .24, C['chrome'], .02); box(.06, .07, .42, x, .24, .24, C['chrome'], .02)
def desk(C):
    slab(2.8, .78, .08, .3, 0, .02, 0, C['ink'], .02); slab(2.7, .7, .86, .28, 0, .02, .08, C['walnut'], .02)
    for i in range(19): box(.05, .03, .74, -1.08 + i * .12, -.335, .14, C['brass'] if i % 6 == 3 else C['walnut'], .012, 2)
    slab(2.84, .82, .09, .32, 0, .02, .94, C['marble'], .025); ringline(outline(2.76, .76, .3, 8), .014, C['lit'], 0, .02, .915)
    for x in (-.78, .78):
        box(.09, .07, .2, x, .1, 1.03, C['ink'], .02); box(.54, .06, .36, x, .1, 1.17, C['ink'], .03); box(.46, .02, .28, x, .065, 1.21, C['scr'], .01, 1); box(.46, .02, .28, x, .135, 1.21, C['lit'], .01, 1); box(.36, .14, .025, x, .3, 1.03, C['cream'], .01, 2)
    lathe([(.1, 0), (.1, .02), (.02, .03), (.02, .06)], 0, -.12, 1.03, C['brass'], 24); ball(.075, 0, -.12, 1.09, C['brass']); box(.14, .24, .02, -.3, -.2, 1.03, C['coral'], .005, 1, rz=.3); box(.14, .24, .02, .33, -.2, 1.03, C['cream'], .005, 1, rz=-.2)
def carousel(C):
    O = oval_(4.7, 2.7); extrude(O, .16, 0, 0, 0, C['ink'], .03); extrude(oval_(4.62, 2.62), .22, 0, 0, .14, C['chrome'], .03); extrude(oval_(4.5, 2.5), .06, 0, 0, .34, C['tyre'], .015)
    n = 44; Q = oval_(3.72, 1.72, 40); L = [0]
    for a, b in zip(Q, Q[1:] + Q[:1]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    def at(s):
        s %= L[-1]; k = max(i for i, l in enumerate(L) if l <= s); a = Q[k % len(Q)]; b = Q[(k + 1) % len(Q)]; t = (s - L[k]) / max(1e-6, L[min(k + 1, len(L) - 1)] - L[k]); return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, math.atan2(b[1] - a[1], b[0] - a[0])
    seam = m('seam', '#4b4860', .6)
    for i in range(n): x, y, a = at(L[-1] * i / n); box(.025, .74, .012, x, y, .398, seam, 0, rz=a)
    extrude(oval_(2.86, .92), .3, 0, 0, .36, C['teal'], .05); extrude(oval_(2.9, .96), .04, 0, 0, .66, C['brass'], .012); ringline(oval_(2.95, 1.0), .02, C['lit'], 0, 0, .46)
    box(.1, .1, .75, 0, 0, .68, C['ink'], .02); box(1.25, .14, .5, 0, 0, 1.35, C['ink'], .05); box(1.1, .02, .36, 0, -.075, 1.42, C['lit'], .02, 1); box(1.1, .02, .36, 0, .075, 1.42, C['lit'], .02, 1)
    for s in (-1, 1): suitcase(0 + .0, s * .092, 1.49, .26, .012, .17, '#2a2440', dict(C, brass=C['lit']))
    q = random.Random(5); cs = ['#c8443c', '#e0a13a', '#2f7f86', '#6a53b5', '#f0e2cb', '#e2679a', '#3f8f5a', '#a5643a']
    for i, c in enumerate(cs): x, y, a = at(L[-1] * (i + .15) / 8 + q.uniform(-.2, .2)); suitcase(x, y, .41, q.uniform(.5, .66), q.uniform(.24, .3) if i % 3 else .44, q.uniform(.42, .55) if i % 3 else .26, c, C, a + q.uniform(-.25, .25))
def scanner(C):
    slab(2.86, .72, .1, .08, 0, 0, .06, C['ink'], .02)
    for x in (-1.2, -.45, .45, 1.2):
        for y in (-.26, .26): box(.08, .08, .48, x, y, 0, C['chrome'], .02)
    box(2.86, .76, .12, 0, 0, .46, C['chrome'], .04); box(2.8, .56, .02, 0, 0, .58, C['tyre'], .005, 1)
    for i in range(6): 
        for s in (-1, 1): o = lathe([(.035, 0), (.035, .54)], 0, 0, 0, C['cream'], 12); o.matrix_world = T(s * (.82 + i * .11), .27, .6, rx=pi / 2)
    box(1.3, .8, .16, 0, 0, 1.2, C['cream'], .07); 
    for y in (-.36, .36): box(1.3, .1, .72, 0, y, .56, C['cream'], .04); box(.8, .03, .1, 0, y * 1.12, 1.0, C['coral'], .015, 2); box(.34, .03, .22, -.3, y * 1.12, .7, C['scr'], .02, 2); box(.09, .04, .09, .3, y * 1.12, .76, C['red'], .03, 2)
    for i in range(6):
        for s in (-1, 1): box(.03, .1, .56, s * .6, -.26 + i * .104, .62, C['ink'], .008, 1)
    lathe([(.07, 0), (.07, .1), (.02, .13)], .45, 0, 1.36, C['red'], 20)
    box(.5, .4, .07, -1.05, 0, .62, C['teal'], .03); suitcase(-1.05, 0, .66, .34, .2, .22, '#e0a13a', C); box(.5, .4, .07, 1.08, 0, .62, C['teal'], .03); box(.18, .26, .06, 1.0, 0, .68, C['coral'], .02)
def globe(C):
    lathe([(1.42, 0), (1.42, .14), (1.32, .2), (1.32, .34), (1.38, .4), (1.34, .46), (1.12, .46), (1.1, .34), (.6, .34)], 0, 0, 0, C['marble'], 72); lathe([(1.12, 0), (1.12, .02), (.5, .02), (.5, 0)], 0, 0, .39, m('water', '#3fc7cf', .08, 0, .45), 64)
    lathe([(1.43, 0), (1.45, .02), (1.43, .04)], 0, 0, .1, C['brass'], 72, cap=False)
    lathe([(.52, .3), (.5, .5), (.3, .62), (.2, .95), (.28, 1.02), (.12, 1.1)], 0, 0, 0, C['brass'], 48)
    c = (0, 0, 2.02); ball(.92, *c, m('sea', '#17647f', .22)); q = random.Random(12)
    land = m('land', '#e0a24a', .35, .5)            # land of an invented world
    for n_, (la, lo) in enumerate(((.5, -1.2), (-.2, -.5), (.75, .3), (.05, 1.0), (-.6, 1.7), (.3, 2.5), (-.1, 3.5), (.8, 4.0), (-.55, -1.7), (-.5, 4.3))):
        N = Vector((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))); A = N.cross(Vector((0, 0, 1))).normalized(); B = N.cross(A); R_ = q.uniform(.3, .46); ph = [q.uniform(0, 6) for _ in range(3)]; V = [tuple(Vector(c) + N * .95)]; K = 40; F = []
        for ring in (.5, 1):
            for i in range(K):
                a = 2 * pi * i / K; r = R_ * ring * (1 + .28 * math.sin(2 * a + ph[0]) + .16 * math.sin(3 * a + ph[1]) + .07 * math.sin(7 * a + ph[2])); p = (N + A * r * math.cos(a) + B * r * math.sin(a)).normalized(); V.append(tuple(Vector(c) + p * (.95 if ring < 1 else .947)))
        for i in range(K): V.append(tuple(Vector(c) + (Vector(V[1 + K + i]) - Vector(c)).normalized() * .91))
        for i in range(K): j = (i + 1) % K; F += [(0, 1 + i, 1 + j), (1 + i, 1 + K + i, 1 + K + j, 1 + j), (1 + K + i, 1 + 2 * K + i, 1 + 2 * K + j, 1 + K + j)]
        o = mesh(V, F); o.data.flip_normals() if (Vector(V[1]) - Vector(V[0])).cross(Vector(V[2]) - Vector(V[0])).dot(N) < 0 else 0; add(o, land); o.data.set_sharp_from_angle(angle=.6)
    ringp = [(1.2 * math.cos(a), 1.2 * math.sin(a), 0) for a in np.linspace(0, 2 * pi, 80)[:-1]]; tube(ringp, .035, C['brass'], closed=True, mw=T(*c, rx=.42, ry=.2), res=3)
    small = dict(body=C['cream'], belly=C['coral'], tail=C['coral'], line=C['amber'], glass=C['glass'], light=C['ink'], metal=C['cream'], dark=C['ink'], tyre=C['tyre'])
    for a in (-1.15, 2.0):
        o = PL.plane(small, 10, 1.3, 0, gear=False, fine=.5); G = T(*c, rx=.42, ry=.2) @ T(rz=a) @ T(1.2, 0, .1) @ Matrix.Scale(.095, 4)
        for k in o: k.matrix_world = G @ k.matrix_world
    for i in range(8): a = i * pi / 4 + .2; ball(.05, 1.22 * math.cos(a), 1.22 * math.sin(a), .5, C['lit'])
def wheel(C, x, y, r, s): o = lathe([(r * .9, 0), (r, .03), (r, .15), (r * .9, .18)], 0, 0, 0, C['tyre'], 32); o.matrix_world = T(x, y - .09, r, rx=-pi / 2); o = lathe([(.01, .02), (r * .3, .02), (r * .6, 0), (r * .62, -.01)], 0, 0, 0, C['chrome'], 24); o.matrix_world = T(x, y + s * .1, r, rx=pi / 2 * (1 if s < 0 else -1) * -1)
def taxi(C):
    """Along x, the bonnet towards +x."""
    def body(P, w, mm, e=.09): o = extrude(P, w, 0, w / 2, 0, mm, e, rx=pi / 2, seg=4); return o
    A = C['amber']; body([(-1.82, .24), (1.8, .24), (1.86, .42), (1.8, .68), (.95, .8), (-1.2, .84), (-1.84, .74), (-1.88, .45)], 1.5, A, .12); body([(-1.25, .8), (.8, .78), (.3, 1.28), (-.95, 1.3)], 1.26, C['glass'], .09); body([(-.98, 1.24), (.32, 1.22), (.22, 1.34), (-.88, 1.36)], 1.22, A, .04)
    for y in (-.62, .62): 
        for a, b in (((-.98, 1.27), (-1.22, .82)), ((.31, 1.25), (.76, .82)), ((-.3, 1.3), (-.32, .82))): tube([(a[0], y * .96, a[1]), (b[0], y * 1.03, b[1])], .04, A, res=2)
    for s in (-1, 1):
        for x in (-1.15, 1.15): wheel(C, x, s * .72, .31, s); tube([(x + .39 * math.cos(a), s * .755, .31 + .39 * math.sin(a)) for a in np.linspace(.1, pi - .1, 16)], .035, C['ink'], res=2)
        for i in range(16): box(.1, .03, .065, -.75 + i * .1, s * .752, .5 + .065 * (i % 2), C['ink'], 0); 
        for x in (-.35, .45): box(.16, .04, .04, x, s * .76, .68, C['chrome'], .012, 2)
        box(.08, .3, .13, 1.83, s * .5, .5, C['lit'], .04); box(.08, .26, .12, -1.86, s * .52, .56, C['red'], .03); box(.12, .16, .12, .68, s * .75, .86, A, .04)
    box(.08, 1.4, .13, 1.87, 0, .27, C['chrome'], .04); box(.08, 1.4, .13, -1.9, 0, .27, C['chrome'], .04); box(.05, .5, .12, 1.86, 0, .48, C['ink'], .02)
    box(.24, .62, .2, -.33, 0, 1.35, C['ink'], .05); box(.26, .5, .12, -.33, 0, 1.39, C['lit'], .03)
def buggy(C):
    """An open airport cart, 3 by 2, the front towards -y; six seats in two rows."""
    slab(2.8, 1.86, .2, .25, 0, 0, .2, C['teal'], .06); slab(2.86, 1.92, .05, .28, 0, 0, .19, C['brass'], .02); slab(2.6, 1.66, .02, .2, 0, 0, .4, C['ink'], .005)
    for x in (-1.15, 1.15):
        for y in (-.55, .55): o = lathe([(.18, 0), (.2, .03), (.2, .17), (.18, .2)], 0, 0, 0, C['tyre'], 28); o.matrix_world = T(x - .1 + (.22 if x > 0 else -.22), y, .2, ry=pi / 2)
    for y in (.1, .92):
        for i in (-1, 0, 1): pad(.84, .6 if y > .5 else .62, .15, .1, i * .88, y - .32, .52, C['cream'], crown=.02, rings=8, piping=C['coral']); pad(.84, .46, .12, .1, i * .88, y - .04, .8, C['coral'], crown=.02, rings=8, piping=C['cream'], rx=pi / 2 - .12)
    box(2.5, .12, .36, 0, -.88, .36, C['teal'], .06); box(2.5, .14, .05, 0, -.88, .72, C['brass'], .02)
    for x in (-1.05, 1.05): lathe([(.01, 0), (.11, .0), (.12, .04), (.1, .06)], 0, 0, 0, C['lit'], 24).matrix_world = T(x, -.93, .55, rx=pi / 2)
def planter(C):
    slab(2.84, .72, .1, .1, 0, 0, 0, C['ink'], .02); slab(2.78, .66, .5, .1, 0, 0, .08, C['cream'], .03); slab(2.86, .74, .07, .12, 0, 0, .56, C['brass'], .02)
    for i in range(12): box(.05, .7, .38, -1.2 + i * .218, 0, .13, C['teal'], .015, 2)
    slab(2.6, .5, .03, .08, 0, 0, .61, m('soil', '#4a2f28', .9), .005); q = random.Random(8); V, F, K = [], [], []
    for i in range(9):
        x = -1.15 + i * .29; y = q.uniform(-.08, .08); n = 9
        for k in range(n): blade(V, F, K, (x, y, .62), k * 2 * pi / n + q.random(), q.uniform(.34, .46), .13, 1.15, 1.5, lin('#1e7a4a'), lin('#8fd45f'), 6, .25)
    coloured(V, F, K, mat('leaf', rough=.5, attr=True, ao=0))
    for i in range(8):
        x = -1.0 + i * .29; c = ('#ff5f8f', '#ffb347', '#fff0dc')[i % 3]; z = .98 + (i % 2) * .1; y = q.uniform(-.12, .12); mm = m('fl' + c, c, .5); tube([(x, y, .6), (x, y, z)], .012, C['green'], res=1)
        for k in range(6): a = k * pi / 3; o = lathe([(.001, 0), (.05, .01), (.055, .03), (.001, .04)], 0, 0, 0, mm, 10, cap=False); o.matrix_world = T(x + .075 * math.cos(a), y + .075 * math.sin(a), z)
        ball(.045, x, y, z + .03, C['amber'])
def trolley(C):
    box(.62, .8, .05, 0, 0, .16, C['chrome'], .02); b = C['brass']
    for x in (-.3, .3):
        tube([(x, .38, .18), (x, .4, .7), (x, .46, 1.02)], .028, b, res=3)
        for y in (-.3, .3): wheel(C, x, y, .09, 1 if y > 0 else -1)
    tube([(-.3, .46, 1.02), (.3, .46, 1.02)], .036, C['coral'], res=3); box(.6, .04, .3, 0, .39, .5, C['teal'], .02)
    suitcase(0, 0, .21, .56, .6, .26, '#c8443c', C); suitcase(.02, .02, .48, .5, .5, .22, '#2f7f86', C, .1); suitcase(-.03, 0, .71, .4, .3, .24, '#e0a13a', C, -.12)
def jet(C):
    o = PL.plane(dict(body=C['cream'], belly=C['teal'], tail=C['teal'], line=C['amber'], glass=C['glass'], light=C['lit'], metal=C['chrome'], dark=C['ink'], tyre=C['tyre']), 10, 1.25, 1.4, gear=False, fine=.7, span=5)
    for k in o: k.matrix_world = Matrix.Scale(.7, 4) @ k.matrix_world

def plain(f):
    """The hotel reads standard materials only: takes the extras out of the file."""
    import json, struct
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); rest = b[20 + n:]
    for k in ('extensionsUsed', 'extensionsRequired'): j.pop(k, None)
    for k in j['materials']: k.pop('extensions', None)
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); open(f, 'wb').write(struct.pack('<III', 0x46546C67, 2, 20 + len(t) + len(rest)) + struct.pack('<II', len(t), 0x4E4F534A) + t + rest)

todo = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for f in (gateseat, desk, carousel, scanner, globe, taxi, buggy, planter, trolley, jet):
    if todo and f.__name__ not in todo: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); kit.M.clear(); Item(f.__name__, 0, 0, 4); f(pal()); bpy.ops.object.select_all(action='DESELECT')
    # one mesh per material keeps the file small
    dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update(); obs = [o for o in bpy.context.scene.objects]
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join()
    out = os.path.join(P, 'assets', f.__name__ + '.glb'); bpy.ops.export_scene.gltf(filepath=out, export_apply=True, export_animations=False, export_yup=True); plain(out)
    v = bpy.context.view_layer.objects.active; print('MADE', f.__name__, [round(x, 2) for x in v.dimensions], [round(min((v.matrix_world @ Vector(c))[i] for c in v.bound_box), 2) for i in range(3)], os.path.getsize(out) // 1024, 'KB', len(v.data.polygons))
