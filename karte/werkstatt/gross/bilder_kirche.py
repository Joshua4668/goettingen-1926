# Bilder für die Kirchen: Ausschnitte des gekauften Blatts (Fenster, Flügelaltar, Altarbilder, Brüstungen).
# ~/.cache/goettingen-1926/venv/Scripts/python.exe karte/werkstatt/gross/bilder_kirche.py <Ordner mit innen_blatt5_kirche.png>
import sys, os, json
from PIL import Image
Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../innen/gross/bilder'); b = Image.open(sys.argv[1] + '/innen_blatt5_kirche.png').convert('RGB'); k = 4096 / 1400
def ab(n, x0, y0, x1, y1, w, h, g=88): b.crop([round(v * k) for v in (x0, y0, x1, y1)]).resize((w, h), 1).save(os.path.join(Z, f'kirche_{n}.webp'), quality=g)
ab('glas_a', 18, 4, 159, 696, 384, 1792); ab('glas_b', 193, 4, 334, 696, 384, 1792); ab('glas_c', 366, 4, 508, 696, 384, 1792); ab('glas_d', 542, 4, 685, 696, 384, 1792)
ab('altar', 703, 27, 1398, 590, 1536, 1244); ab('predella', 790, 612, 1310, 674, 1024, 122); ab('michael', 0, 702, 349, 1398, 768, 1536); ab('maria', 351, 702, 699, 1398, 768, 1536)
ab('gruen', 703, 703, 1396, 916, 1536, 472); ab('apostel', 703, 1052, 1396, 1256, 1536, 452); ab('ranken', 703, 1262, 1396, 1396, 1536, 298)
st = b.crop([round(v * k) for v in (740, 927, 1092, 1043)]).resize((1026, 342), 1); q = Image.new('RGB', (1026, 1026)); [q.paste(st, (0, 342 * i)) for i in range(3)]; q.resize((1024, 1024)).save(os.path.join(Z, 'kirche_sterne.webp'), quality=88)
B = 'karte/innen/gross/bilder/kirche_'; p = os.path.join(Z, '../stoffe.json'); s = json.load(open(p, encoding='utf8'))
for x, tag in zip('abcd', (30., 30., 30., 18.)): s['glas_' + x] = dict(art='fenster', bild=B + f'glas_{x}.webp', meter=0, hell=1.35, tag=tag)
for n, g in (('altar', .3), ('predella', .3), ('michael', .15), ('maria', .15), ('gruen', .15), ('sterne', .05), ('apostel', .15), ('ranken', .05)): s['k_' + n] = dict(bild=B + n + '.webp', meter=0, glanz=g, unruhe=.03)
s['k_sterne']['meter'] = 4.2; s['werkstein'] = dict(bild='karte/innen/gross/bilder/kalk.webp', meter=1.7, glanz=.08)
open(p, 'w', encoding='utf8', newline='\n').write('{\n' + ',\n'.join(json.dumps(a) + ': ' + json.dumps(v) for a, v in s.items()) + '\n}\n')
