SIZE = dict(gateseat=(3, 1, 1.35, .62), desk=(3, 1, 1.95), carousel=(5, 3, 2.3), scanner=(3, 1, 1.85), globe=(3, 3, 3.9), taxi=(4, 2, 1.95), buggy=(3, 2, 1.3, .7), planter=(3, 1, 1.4), trolley=(1, 1, 1.35))
def own(model, name, x, y, rot=4, **k):
    s = SIZE[model]; put('model', x, y, rot, name, model=model, width=s[0], depth=s[1], height=s[2], solid=True, **({'seatHeight': s[3]} if len(s) > 3 else {}), **k)
# the gates
for x, r, y in ((10, 4, 20), (13, 4, 20), (21, 4, 20), (24, 4, 20), (10, 0, 22), (23, 0, 22)): own('gateseat', 'Gate seats', x, y, r)
for x in (9, 12, 20, 23): own('planter', 'Flower box', x, 23)
put('palm', 26, 22, 4, 'Palm'); put('palm', 9, 20, 4, 'Palm')
# the hall
own('desk', 'Check-in desk 1', 10, 25); own('desk', 'Check-in desk 2', 13, 25); own('scanner', 'Security', 15, 27, 2)
own('carousel', 'Baggage belt', 21, 25); own('trolley', 'Luggage trolley', 20, 29); own('trolley', 'Luggage trolley', 9, 28, 2); own('trolley', 'Luggage trolley', 26, 29, 6)
put('sofa', 10, 28, 4, 'Waiting sofa'); put('plant', 14, 28, 4, 'Fern'); put('plant', 26, 24, 4, 'Fern')
# the street
own('taxi', 'Taxi', 9, 31); own('taxi', 'Taxi', 14, 31); own('buggy', 'Airport buggy', 19, 32)
for x in (9, 15, 21, 26): put('light', x, 30, 4, 'Street light', on=True)
# the square
own('globe', 'Globe fountain', 30, 26)
for x, y in ((28, 21), (31, 21)): put('table', x, y, 4, 'Cafe table'); put('chair', x - 1 if x == 28 else x + 2, y, 2 if x == 28 else 6, 'Cafe chair'); put('chair', x, y + 1, 0, 'Cafe chair'); 
for x, y, r in ((27, 26, 4), (35, 26, 4)): put('bench', x, y, r, 'Bench')
own('planter', 'Flower box', 32, 34); own('planter', 'Flower box', 27, 32)
put('palm', 35, 34, 4, 'Palm'); put('palm', 27, 34, 4, 'Palm'); put('palm', 35, 30, 4, 'Palm'); put('palm', 27, 24, 4, 'Palm')
for x, y in ((35, 23), (35, 32), (28, 30)): put('light', x, y, 4, 'Street light', on=True)
EXTRA = dict(people=['rook', 'lioness', 'sola', 'cub'], stock=[dict(id='jet', kind='model', model='jet', x=0, y=0, rot=4, name='Jet', solid=True, width=7, depth=7, height=4.5)])
