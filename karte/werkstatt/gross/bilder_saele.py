# Bilder für Rathaus und Theater: Ausschnitte des gekauften Blatts (Wandmalerei, Wappen, Vorhang, Wolkenfries, Kulisse).
# ~/.cache/goettingen-1926/venv/Scripts/python.exe karte/werkstatt/gross/bilder_saele.py <Ordner mit innen_blatt6_saele.png>
import sys, os, json
from PIL import Image
Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../innen/gross/bilder'); b = Image.open(sys.argv[1] + '/innen_blatt6_saele.png').convert('RGB'); k = 4096 / 1400
def ab(n, x0, y0, x1, y1, w, h, g=88): b.crop([round(v * k) for v in (x0, y0, x1, y1)]).resize((w, h), 1).save(os.path.join(Z, f'saele_{n}.webp'), quality=g)
ab('wand', 0, 0, 700, 696, 1536, 1536); ab('wappen', 701, 1, 1400, 699, 1024, 1024); ab('vorhang', 0, 701, 700, 1398, 1536, 1536); ab('wolken', 701, 722, 1400, 1030, 1536, 678); ab('kulisse', 701, 1053, 1400, 1398, 1536, 758)
B = 'karte/innen/gross/bilder/'; p = os.path.join(Z, '../stoffe.json'); s = json.load(open(p, encoding='utf8'))
s['s_wand'] = dict(bild=B + 'saele_wand.webp', meter=4.6, glanz=.05, unruhe=.03)
for n in ('wappen', 'vorhang', 'wolken', 'kulisse'): s['s_' + n] = dict(bild=B + f'saele_{n}.webp', meter=0, glanz=.08, unruhe=.03)
s['buecher'] = dict(bild=B + 'auditorium_buecher.webp', meter=2.0, glanz=.15); s['fliesen'] = dict(bild=B + 'auditorium_fliesen.webp', meter=1.8, glanz=.3)
open(p, 'w', encoding='utf8', newline='\n').write('{\n' + ',\n'.join(json.dumps(a) + ': ' + json.dumps(v) for a, v in s.items()) + '\n}\n')
