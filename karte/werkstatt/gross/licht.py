# Lichtbilder aus Blender glätten und als .webp ablegen (läuft in der Python-Umgebung der Werkstatt). Gespeichert ist Wurzel(Licht/8), das Spiel rechnet zurück.
# Je Lichtbild zwei Dateien: <name>.webp nur Helligkeit (grau), <name>_ton.webp Farbton in halber Größe. In einem Bild gäbe das schnelle Grafikformat Farbflecken
# auf glatten Decken, und das feine (high_quality) braucht ohne Grafikkarte beim Einlesen über 20 Minuten.
import sys, os, glob, numpy as np, cv2


def datei(z, bild, guete, umlegen):
    ok, b = cv2.imencode('.webp', (np.clip(bild, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, guete]); open(z, 'wb').write(b.tobytes())
    if not os.path.exists(z + '.import'):
        n = os.path.basename(z); open(z + '.import', 'w', newline='\n').write(f'[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://karte/innen/gross/{n}"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=false\nmipmaps/generate=true\n{umlegen}detect_3d/compress_to=0\n')


def ablegen(z, w):
    L = w.max(-1); ton = np.where(L[..., None] > .012, (w / np.maximum(L, 1e-4)[..., None]) ** 2, 1).astype(np.float32)
    # Helligkeit zusätzlich im Alphakanal: Den speichert die Grafikkarte fein abgestuft
    datei(z, np.repeat(L[..., None], 3, -1), 92, 'process/channel_remap/alpha=0\nprocess/fix_alpha_border=false\n')
    datei(z[:-5] + '_ton.webp', cv2.resize(ton, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)[..., ::-1], 90, '')


if __name__ == '__main__':
    tmp, ziel, name = sys.argv[1:4]
    for f in sorted(glob.glob(os.path.join(tmp, f'{name}_*.npy'))):
        a = np.load(f).astype(np.float32); c, da = a[..., :3], (a[..., 3] > .5); c = np.nan_to_num(c); w = np.sqrt(np.clip(c / 8, 0, 1))
        # Kachelbilder ohne Rauschen: Kanten bleiben, weil nur ähnlich helle Nachbarn mitteln
        w = cv2.bilateralFilter(w, 0, .05, 2.0); w = cv2.bilateralFilter(w, 0, .025, 2.8)
        leer = ~w.any(-1); r = w.copy()
        for _ in range(12):   # Ränder nach außen füllen, damit verkleinerte Stufen nicht dunkel werden
            g = cv2.blur(r, (5, 5)); n = cv2.blur((~leer).astype(np.float32), (5, 5)); neu = leer & (n > 0); r[neu] = g[neu] / n[neu][:, None]; leer &= ~neu
        z = os.path.join(ziel, os.path.basename(f)[:-4] + '.webp'); ablegen(z, r); os.remove(f)
        print(os.path.basename(z), f'{os.path.getsize(z) // 1024} KB, Mittel {float(c[da].mean()) if da.any() else 0:.2f}')
