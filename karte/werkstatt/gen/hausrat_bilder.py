# Gemalte Oberflächen für Stände, Schirme, Lauben, Gräber, Möbel, Plakate (hausrat.py) und Standbilder (standbilder.py): 40 Bilder in zwei Spalten (WebP wird nicht höher als 16383), SCHICHT nennt die Reihenfolge.
# Bauen: python karte/werkstatt/gen/hausrat_bilder.py <stoffe_blatt.png> <plakat_blatt.png> -> karte/material/hausrat.webp und hausrat_n.webp. Einige Bilder kommen aus wagen.webp und zunft.webp.
# Herkunft und Kosten der beiden Blätter: zielbilder/rest/AUSGABEN.md
import os, sys
BLATT = ['streifen', 'tuch', 'schindel', 'laub', 'grab', 'bronze', 'sandstein', 'zinkdach', 'samt', 'decke', 'karo', 'gusseisen', 'nussholz', 'vorhang', 'schirm', 'email']
PLAKAT = ['zirkus', 'tanz', 'konzert', 'variete', 'kaffee', 'licht', 'rad', 'messe', 'ball', 'theater', 'zettel', 'zeitung', 'land', 'dame', 'still', 'schiff']
SCHICHT = [n for n in BLATT if n != 'streifen'] + [n for n in PLAKAT if n != 'rad'] + ['holz', 'bretter', 'metall', 'messing', 'stirn', 'leinen', 'sack', 'schild', 'tafel', 'glas']   # das Radrennen bleibt draußen: Helme wie auf dem Bild gab es 1926 nicht
KACHEL = dict.fromkeys(SCHICHT, 1) | dict(tuch=.8, schindel=1.0, laub=.55, grab=1.1, bronze=.9, sandstein=1.3, zinkdach=.9, samt=.8, decke=.62, karo=.5, gusseisen=.6, nussholz=.75, vorhang=.7, schirm=.35, email=.5, holz=.62, bretter=1.1, metall=.4, messing=.4, leinen=.5, sack=.5)   # Meter je Bild
REIHEN = ('bretter',)   # vier gemalte Bretter untereinander
if __name__ == '__main__':
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    from scipy.ndimage import gaussian_filter
    KARTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); lade = lambda p: Image.open(p).convert('RGB'); A, P = lade(sys.argv[1]), lade(sys.argv[2]); F = A.width // 4; G = 512; farben, reliefs = [], []
    alt = dict(holz=('wagen', 0), bretter=('wagen', 1), metall=('wagen', 2), sack=('wagen', 7), stirn=('wagen', 11), leinen=('zunft', 12), messing=('zunft', 17)); B = {n: lade(os.path.join(KARTE, 'material', n + '.webp')) for n in ('wagen', 'zunft')}
    rand = dict(tuch=.05, schindel=.01, grab=.05, bronze=.03, sandstein=.13, samt=.04, email=.13, nussholz=.01, vorhang=.03)
    def nahtlos(a, achse):   # die Stelle suchen, an der sich das Bild am besten wiederholt, und dort überblenden
        a = np.moveaxis(a, achse, 0); n = len(a); u = n // 10; L = min(range(int(n * .70), n - u), key=lambda l: np.abs(a[:u] - a[l:l + u]).mean()); q = a[:L].copy(); t = np.linspace(0, 1, u)[:, None, None]; q[:u] = a[L:L + u] * (1 - t) + a[:u] * t; return np.moveaxis(q, 0, achse)
    def holen(n):
        q = B[alt[n][0]]; w = q.width; return q.crop((0, alt[n][1] * w, w, (alt[n][1] + 1) * w)).resize((G, G), Image.LANCZOS)
    def schrift(oben, unten):   # zwei Schilder übereinander: (Grund, Text, Farbe, Größe), mit dem Pinsel ein wenig ungleichmäßig
        aus = Image.new('RGB', (G, G)); w = np.random.default_rng(4)
        for i, (grund, zeilen, farbe, gross) in enumerate((oben, unten)):
            m = Image.new('L', (G * 2, G)); d = ImageDraw.Draw(m)
            for k, z in enumerate(zeilen): d.text((G, G * (.5 + (k - (len(zeilen) - 1) / 2) * .36)), z, 255, ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf', gross), 'mm')
            m = np.asarray(m.resize((G, G // 2), Image.LANCZOS), 'float32') / 255; r = gaussian_filter(w.random(m.shape), 3); r = (r - r.min()) / np.ptp(r); m = (m * np.clip(.35 + 1.6 * r, 0, 1))[..., None]; g = np.asarray(grund.resize((G, G // 2)), 'float32'); aus.paste(Image.fromarray((g * (1 - m) + np.array(farbe) * m).clip(0, 255).astype('uint8')), (0, i * G // 2))
        return aus
    for n in SCHICHT:
        if n in alt: a = np.asarray(holen(n), 'float32')
        elif n == 'glas':   # Scheibe, in der sich der Himmel spiegelt
            y, x = np.mgrid[0:G, 0:G] / G; w = gaussian_filter(np.random.default_rng(2).random((G, G)), (30, 8)); w = (w - w.min()) / np.ptp(w); s = np.clip(np.sin((x + y * .6) * 7) * 3 - 1.6, 0, 1) * .35 + (1 - y) * .55 + w * .25; a = np.array([34, 44, 54]) * (1 - s[..., None]) + np.array([150, 176, 188]) * s[..., None]
        elif n in ('schild', 'tafel'):
            q = np.asarray(holen('bretter').crop((0, 0, G, G // 2)), 'float32'); q = q.mean(2, keepdims=True); weiss = Image.fromarray((np.array([236, 226, 200]) * np.clip(.62 + .5 * q / q.mean() * .8, 0, 1.03)).clip(0, 255).astype('uint8')); f = lambda i: A.crop((i % 4 * F + F // 7, i // 4 * F + F // 7, i % 4 * F + F * 6 // 7, i // 4 * F + F * 6 // 7))
            a = np.asarray(schrift((weiss, ('STRASSE', 'GESPERRT'), (120, 28, 20), 150), (weiss, ('BADEN', 'VERBOTEN'), (34, 40, 52), 150)) if n == 'schild' else schrift((holen('messing'), ('WILHELM IV.',), (46, 30, 14), 128), (f(4), ('HIER RUHT', 'IN FRIEDEN'), (70, 62, 52), 112)), 'float32')
        else:
            ganz = n in PLAKAT; q, i = (P, PLAKAT.index(n)) if ganz else (A, BLATT.index(n)); r = int((.012 if ganz else rand.get(n, .008)) * F); a = np.asarray(q.crop((i % 4 * F + r, i // 4 * F + r, i % 4 * F + F - r, i // 4 * F + F - r)), 'float32')
            if not ganz:
                if n not in ('schindel', 'laub', 'karo', 'decke'): l = a.mean(2); g = gaussian_filter(l, len(l) * .16, mode='nearest')[..., None]; a = a * (g.mean() / g) ** .85   # große Flecken ausgleichen
                a = nahtlos(nahtlos(a, 1), 0)
            a = np.asarray(Image.fromarray(a.clip(0, 255).astype('uint8')).resize((G, G), Image.LANCZOS), 'float32')
        farben.append(a.astype('uint8')); l = a.mean(2) / 255; k = .35 if n in PLAKAT + ['schild', 'tafel'] else dict(email=1., gusseisen=1.6, leinen=1.5, karo=.8, samt=1.4, messing=1.5).get(n, 2.4); h = sum(v * gaussian_filter(l, o, mode='wrap') for v, o in ((.5, 1), (1.2, 2.5), (1.2, 6)))
        v = np.stack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k, np.ones_like(h)], 2); v /= np.linalg.norm(v, axis=2, keepdims=True); reliefs.append(np.asarray(Image.fromarray(((v * .5 + .5) * 255).astype('uint8')).resize((256, 256), Image.LANCZOS)))
    for l, n in ((farben, 'hausrat'), (reliefs, 'hausrat_n')): Image.fromarray(np.concatenate([np.concatenate(l[i:i + 2], 1) for i in range(0, len(l), 2)])).save(os.path.join(KARTE, 'material', n + '.webp'), quality=90, method=6)
    print(len(SCHICHT), 'Bilder')
