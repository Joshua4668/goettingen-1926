# Baut texturen_neu/schilder2.png: die Schildertafel des Spiels mit den gemalten Reklamebildern (reklame.png), Schrift wie bisher.
# Aufruf im Spielordner: python -X utf8 schilderbild.py <texturen_neu>
import json, re, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
T = sys.argv[1]; W = 'karte/werkstatt/'; A = Image.open('karte/material/schilder2.png').convert('RGB'); R = Image.open(T+'/reklame.png').convert('RGB'); g = json.load(open(W+'recherche/grafiken.json', encoding='utf8'))
D = ImageDraw.Draw(A); cw, ch = R.width/6, R.height/4
def text(t, k, cx, cy, w, h, fill):
    s = int(h*1.3)
    while s > 8:
        f = ImageFont.truetype(f'{W}fonts/{k}.ttf', s); b = D.textbbox((0, 0), t, font=f)
        if b[2]-b[0] <= w and b[3]-b[1] <= h: break
        s -= 2
    D.text((cx-(b[0]+b[2])/2, cy-(b[1]+b[3])/2), t, font=f, fill=fill)
hell = lambda q: .3*q[0]+.59*q[1]+.11*q[2]
for i, l in enumerate(g['emaille'][:22]):
    x, y = (i % 16)*256, 1920+(i//16)*340; c, r = i % 6, i//6
    A.paste(R.crop((int(c*cw)+3, int(r*ch)+3, int((c+1)*cw)-3, int((r+1)*ch)-3)).resize((256, 340), Image.LANCZOS), (x, y))
    grund = np.array(A.crop((x+30, y+26, x+226, y+60))).reshape(-1, 3).mean(0); creme = (250, 238, 208) if hell(grund) < 135 else (46, 32, 26)
    rahmen = np.array(A.crop((x+9, y+60, x+15, y+280))).reshape(-1, 3); q = tuple(int(v) for v in np.median(rahmen, 0)); zwei = q if abs(hell(q)-hell(grund)) > 80 else creme
    n = re.sub(r'^Plakat: ', '', l['text']); w = re.split(r' - |, ', n)[0].split(' '); k = ['jugendstil', 'grotesk', 'fraktur', 'jugendstil', 'grotesk'][i % 5]
    text(' '.join(w[:-1]) if len(w) > 1 else w[0], k, x+128, y+46, 200, 38, creme); text(w[-1] if len(w) > 1 else 'täglich', k, x+128, y+292, 200, 44, zwei)
A.save(T+'/schilder2.png'); A.crop((0, 1920, 4096, 2600)).resize((2048, 340)).save(sys.argv[2])
