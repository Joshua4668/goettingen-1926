# Lichtbilder aus Blender glätten und als .webp ablegen (läuft in der Python-Umgebung der Werkstatt). Gespeichert ist Wurzel(Licht/8), das Spiel rechnet zurück.
import sys, os, glob, numpy as np, cv2
tmp, ziel, name = sys.argv[1:4]
for f in sorted(glob.glob(os.path.join(tmp, f'{name}_*.npy'))):
    a = np.load(f).astype(np.float32); c, da = a[..., :3], (a[..., 3] > .5); c = np.nan_to_num(c); w = np.sqrt(np.clip(c / 8, 0, 1))
    # Kachelbilder ohne Rauschen: Kanten bleiben, weil nur ähnlich helle Nachbarn mitteln
    w = cv2.bilateralFilter(w, 0, .05, 2.0); w = cv2.bilateralFilter(w, 0, .025, 2.8)
    leer = ~w.any(-1); r = w.copy()
    for _ in range(12):   # Ränder nach außen füllen, damit verkleinerte Stufen nicht dunkel werden
        g = cv2.blur(r, (5, 5)); n = cv2.blur((~leer).astype(np.float32), (5, 5)); neu = leer & (n > 0); r[neu] = g[neu] / n[neu][:, None]; leer &= ~neu
    z = os.path.join(ziel, os.path.basename(f)[:-4] + '.webp'); ok, b = cv2.imencode('.webp', cv2.cvtColor((r * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 92]); open(z, 'wb').write(b.tobytes()); os.remove(f)
    if not os.path.exists(z + '.import'):
        n = os.path.basename(z); open(z + '.import', 'w', newline='\n').write(f'[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://karte/innen/gross/{n}"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=true\nmipmaps/generate=true\ndetect_3d/compress_to=0\n')
    print(os.path.basename(z), f'{os.path.getsize(z) // 1024} KB, Mittel {float(c[da].mean()) if da.any() else 0:.2f}')
