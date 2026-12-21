"""Генерує SVG-карту областей для блоку «Хто може подаватися» на сторінці «Впливай».

Межі областей: © учасники OpenStreetMap (ODbL), файл UA_FULL_Ukraine.geojson
з https://github.com/EugeneBorshch/ukraine_geojson

Запуск:  pip install shapely
         python3 tools/make-map.py шлях/до/UA_FULL_Ukraine.geojson > /tmp/map.svg
Результат вставляється в tools/extra/vplyvai.html замість старого <svg class="vp-map-svg">.
"""
import json, math, sys
from shapely.geometry import Polygon
from shapely.ops import unary_union

# iso3166-2 → (id, назва в чипі). Області програми — ті, що мають назву.
ACTIVE = {
    'UA-63': ('kharkivska', 'Харківська'), 'UA-59': ('sumska', 'Сумська'),
    'UA-74': ('chernihivska', 'Чернігівська'), 'UA-12': ('dnipropetrovska', 'Дніпропетровська'),
    'UA-23': ('zaporizka', 'Запорізька'), 'UA-65': ('khersonska', 'Херсонська'),
    'UA-48': ('mykolaivska', 'Миколаївська'), 'UA-51': ('odeska', 'Одеська'),
    'UA-71': ('cherkaska', 'Черкаська'), 'UA-35': ('kirovohradska', 'Кіровоградська'),
}
W = 1000          # ширина viewBox
TOL = 0.012       # спрощення меж, у градусах

feats = json.load(open(sys.argv[1], encoding='utf-8'))['features']
def geom(g):
    # у джерелі острови інколи записано як кільця одного Polygon — збираємо кожне кільце окремо
    rings = g['coordinates'] if g['type'] == 'Polygon' else [r for poly in g['coordinates'] for r in poly]
    return unary_union([Polygon(r).buffer(0) for r in rings if len(r) > 3])

geoms = [(f['properties'], geom(f['geometry'])) for f in feats]
allg = unary_union([g for _, g in geoms])
minx, miny, maxx, maxy = allg.bounds
kx = math.cos(math.radians((miny + maxy) / 2))
s = W / ((maxx - minx) * kx)
H = round((maxy - miny) * s)

def path(g):
    g = g.simplify(TOL, preserve_topology=True)
    out = []
    polys = g.geoms if g.geom_type == 'MultiPolygon' else [g]
    for p in polys:
        for ring in [p.exterior]:  # внутрішні «дірки» (Київ, Севастополь) закриває підкладка
            pts = ['%.1f %.1f' % ((x - minx) * kx * s, (maxy - y) * s) for x, y in ring.coords[:-1]]
            out.append('M' + 'L'.join(pts) + 'Z')
    return ''.join(out)

# підкладка: контур усієї країни без внутрішніх дірок
base = unary_union([g.buffer(0.01) for _, g in geoms]).buffer(-0.01)
print('<svg class="vp-map-svg" viewBox="0 0 %d %d" role="img" aria-labelledby="vp-map-title">' % (W, H))
print('  <title id="vp-map-title">Карта України: 10 областей програми «Впливай» виділено фіолетовим</title>')
print('  <path class="vp-map-base" d="%s"/>' % path(base))
rest, act = [], []
for props, g in geoms:
    iso = props.get('iso3166-2')
    if iso in ACTIVE:
        oid, name = ACTIVE[iso]
        act.append('  <path class="vp-map-region is-active" data-region="%s" d="%s"><title>%s</title></path>' % (oid, path(g), name))
    else:
        rest.append('  <path class="vp-map-region" d="%s"/>' % path(g))
print('\n'.join(rest + act))
print('</svg>')
