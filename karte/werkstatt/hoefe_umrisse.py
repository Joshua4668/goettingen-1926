"""Trägt neu gefundene Höfe in geo_in/hoefe.json ein, danach die Kacheln neu bauen. Vorhandene Einträge bleiben.
Aufruf: bash werkzeuge/hoefe.sh liste.json; python karte/werkstatt/hoefe_umrisse.py liste.json   (braucht shapely, etwa das Python aus ~/.cache/goettingen-1926/venv)
Ein Streifen, der für ein Haus zu schmal ist, bekommt von Hand "zu": true: Dort entsteht kein Haus, nur die Fenster bleiben zu."""
import glob, json, sys
from pathlib import Path
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

G = .2  # Raster aus tests/hoefe.gd
ziel = Path(__file__).parent / 'geo_in' / 'hoefe.json'; da = json.loads(ziel.read_text(encoding='utf-8')); neu = 0
for p in sorted(glob.glob(sys.argv[1] + '*')):
    for h in json.loads(Path(p).read_text(encoding='utf-8'))['hoefe']:
        if h['art'] != 'hof' or h['flaeche'] < 1: continue
        ort = Point(h['ort'][0], -h['ort'][2])  # in der Werkstatt zählt y nach Norden
        if any(Polygon(d['ring']).distance(ort) < .5 for d in da): continue
        g = unary_union([box(x * G - G / 2, -z * G - G / 2, x * G + G / 2, -z * G + G / 2) for x, z in h['zellen']]).buffer(.5).buffer(-.4)
        g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area); g = Polygon(g.exterior).simplify(.15); neu += 1
        da.append(dict(ort=[round(ort.x, 1), round(ort.y, 1)], flaeche=round(h['flaeche'], 1), ring=[[round(x, 1), round(y, 1)] for x, y in g.exterior.coords[:-1]]))
ziel.write_text('[\n' + ',\n'.join(json.dumps(d, separators=(',', ':')) for d in da) + '\n]\n', encoding='utf-8', newline='\n')
print(neu, 'Höfe neu,', len(da), 'insgesamt')
