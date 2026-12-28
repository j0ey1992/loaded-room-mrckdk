"""The plan of the airport: rows, and where everything stands. python3 source/layout.py writes world.json."""
import json, os, sys
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
W, D = 42, 38
def level(x, y):
    if 9 <= x <= 26 and 17 <= y <= 20: return '1'      # the gates, one step up along the big window
    if 9 <= x <= 35 and 21 <= y <= 31: return '0'      # hall, street
    if 27 <= x <= 35 and 17 <= y <= 20: return '0'     # city square
    return 'x'
rows = [''.join(level(x, y) for x in range(W)) for y in range(D)]
objs = []
def put(kind, x, y, rot=4, name=None, id=None, **k):
    n = sum(o['kind'] == kind and o.get('model') == k.get('model') for o in objs) + 1
    objs.append(dict(id=id or f"{k.get('model') or kind.lower()}-{n}", kind=kind, x=x, y=y, rot=rot, name=name or kind.title(), **k))
put('spawn', 30, 31, 4, 'Entrance', 'start')
if os.path.exists(os.path.join(P, 'source', 'pieces.py')) and '--stock' not in sys.argv:
    exec(open(os.path.join(P, 'source', 'pieces.py')).read())
else:
    for x in (10, 14, 18, 22): put('sofa', x, 18, 4, 'Gate seats')
    for x in (11, 15, 20): put('bar', x, 22, 4, 'Check-in desk')
    put('roadster', 13, 29, 4, 'Taxi'); put('roadster', 20, 29, 4, 'Taxi')
    put('tree', 28, 18, 4, 'Palm'); put('tree', 33, 18, 4, 'Palm')
    for x, y in ((9, 27), (17, 27), (25, 27), (35, 24)): put('light', x, y, 4, 'Street light', on=True)
world = dict(format='loaded-studio/1', title='Skyline Airport', slug='skyline-airport',
    description='An airport on the roof of the city. Check in, watch the planes from the gates and stroll down to the taxis at sunset.',
    mode='room', category='room', seconds=90, points=25, palette='sunset', surface='marble', skyline=True, rows=rows, objects=objs)
if os.path.exists(os.path.join(P, 'assets', 'room.glb')): world.update(shell='room', skyline=False)
if 'EXTRA' in globals(): world.update(EXTRA)
json.dump(world, open(os.path.join(P, 'world.json'), 'w'), indent=1, ensure_ascii=False)
