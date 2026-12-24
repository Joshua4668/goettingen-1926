# Macht aus den mit kachel.py geschnittenen Feldern (Ordner k) die Schichten haeuser_<stoff>_<nr>.png für die Texturarrays in haeuser.gd.
# Aufruf in texturen_neu: python werkzeug/haeuserbild.py <ordner mit den Feldern> <ordner für die Vorschau>
# Schicht 0 ist immer das vorhandene Bild. Dachreihen liegen danach genau auf den gebauten Reihen, die Ziegelschicht im Putz hat Deckkraft 0, wo Ziegel frei liegen.
import sys, numpy as np
from PIL import Image, ImageFilter
K, V = sys.argv[1], sys.argv[2]; NUR = sys.argv[3:]   # NUR: Stoffe, sonst alle
# Stoff: Größe, Schichten (Bild, Zielstärke des Reliefs, Reihen bei Dächern)
PLAN = {'putz': (2048, [('putz', 0, 0), ('putz_glatt', 5, 0), ('putz_kelle', 11, 0), ('putz_ziegel', 17, 0), ('putz_quader', 9, 0), ('putz_rau', 6, 0)]),
        'backstein': (1024, [('backstein', 0, 0), ('backstein_kreuz', 17, 0), ('backstein_dunkel', 15, 0), ('backstein_schlaemm', 15, 0), ('backstein_bunt', 18, 0)]),
        'ziegel': (1024, [('ziegel', 0, 5), ('dach_biber', 15, 6), ('dach_hohl', 19, 5), ('dach_moos', 19, 5), ('dach_flick', 19, 5)]),
        'holz': (1024, [('holz', 0, 0), ('holz_beil', 12, 0), ('holz_alt', 18, 0), ('holz_farbe', 9, 0), ('holz_glatt', 8, 0)]),
        'bruchstein': (1024, [('bruchstein', 0, 0), ('bruchstein_wild', 18, 0)])}
def versatz(a, r):   # Zeile, an der eine Ziegelreihe endet: stärkster Sprung von hell nach dunkel
    z = a.mean((1, 2)); n = len(z); p = n/r; g = np.roll(z, -8)-np.roll(z, 8); q = np.arange(n)
    s = [sum(g[int(round(o+i*p)) % n] for i in range(r)) for o in range(int(p))]; return int(np.argmin(s))
for stoff, (gr, l) in PLAN.items():
    if NUR and stoff not in NUR: continue
    bogen = Image.new('RGB', (len(l)*410, 400))
    for i, (name, st, reihen) in enumerate(l):
        o = '.' if i == 0 else K
        b = Image.open(f'{o}/{name}.png').convert('RGB'); n = np.asarray(Image.open(f'{o}/{name}_n.png').convert('RGB')).astype(float)/127.5-1
        if reihen:
            v = versatz(np.asarray(b).astype(float), reihen); b = Image.fromarray(np.roll(np.asarray(b), -v, 0)); n = np.roll(n, -v, 0); print(name, 'verschoben um', v)
        if st: n[..., :2] *= st/(n[..., :2].std()*127.5); n[..., 2] = np.maximum(n[..., 2], .05); n /= np.linalg.norm(n, axis=2, keepdims=True)
        n = Image.fromarray(np.clip(n*127.5+127.5, 0, 255).astype(np.uint8)).resize((gr, gr), Image.BOX); b = b.resize((gr, gr), Image.LANCZOS)
        if name == 'putz_ziegel':
            a = np.asarray(b).astype(float); s = a[..., 0]-a[..., 2]   # Ziegel und Mörtel sind rötlicher als der Putz
            q = Image.fromarray(((s > 72)*255).astype(np.uint8)).resize((512, 512), Image.BOX).point(lambda x: 255*(x > 110)).filter(ImageFilter.MedianFilter(5))
            t = Image.new('L', (1536, 1536)); [t.paste(q, (x*512, y*512)) for x in range(3) for y in range(3)]   # Fugen schließen, über den Rand hinweg
            t = t.filter(ImageFilter.MaxFilter(23)).filter(ImageFilter.MinFilter(17)).filter(ImageFilter.GaussianBlur(2)).crop((512, 512, 1024, 1024)).resize((gr, gr), Image.BICUBIC)
            m = np.clip((np.asarray(t).astype(float)-100)/60, 0, 1); b = Image.fromarray(np.dstack([a, 255*(1-m)]).astype(np.uint8)); print('Ziegelanteil', m.mean().round(2))
        elif stoff == 'putz': b.putalpha(255)
        b.save(f'haeuser_{stoff}_{i}.png'); n.save(f'haeuser_{stoff}_{i}_n.png'); w = b.resize((400, 400))
        if name == 'putz_ziegel': bogen.paste((90, 140, 90), (i*410, 0, i*410+400, 400)); w.putalpha(w.getchannel('A').point(lambda x: 255-x))
        bogen.paste(w, (i*410, 0), w if name == 'putz_ziegel' else None)
    bogen.save(f'{V}/schichten_{stoff}.png')
