# Schneidet die Straßenbilder zurecht. python -X utf8 strassenbild.py <texturen_neu> <vorschau.jpg>
# strasse_blatt3 ist Stein auf Stein über pflaster/platten/asphalt gemalt. Der Rand jedes Feldes kommt aus dem alten, nahtlosen Bild,
# eingefärbt mit dem Farbunterschied der Umgebung: so bleibt die Kachel nahtlos und liegt genau über der alten.
import sys, subprocess, numpy as np
from PIL import Image
T = sys.argv[1]; W = T+'/werkzeug/'; N = 2048
def weich(x, s):   # Gauß mit Umlauf
    f = np.fft.fftfreq(x.shape[0]); g = np.exp(-2*(np.pi*f*s)**2); return np.fft.ifft2(np.fft.fft2(x, axes=(0, 1))*(g[:, None]*g[None])[..., None], axes=(0, 1)).real
def versatz(a, b):   # verschobene Lage finden (Phasenkorrelation der Helligkeit)
    a, b = [x.mean(2)-weich(x.mean(2)[..., None], 30)[..., 0] for x in (a, b)]; F = np.fft.fft2(a)*np.conj(np.fft.fft2(b)); c = np.fft.ifft2(F/np.maximum(np.abs(F), 1e-6)).real; i = np.unravel_index(c.argmax(), c.shape); return [(q+N//2) % N-N//2 for q in i], c.max()/c.std()
B = np.asarray(Image.open(T+'/strasse_blatt3_belag.png').convert('RGB')).astype(np.float32); aus = []
for i, (alt, neu) in enumerate([('pflaster', 'strasse_pflaster_gras'), ('pflaster', 'strasse_pflaster_fahrt'), ('platten', 'strasse_platten'), ('asphalt', 'strasse_asphalt')]):
    n = B[i//2*N:(i//2+1)*N, i % 2*N:(i % 2+1)*N]; a = np.asarray(Image.open(f'{T}/{alt}.png').convert('RGB')).astype(np.float32)
    v, guete = versatz(a, n); print(neu, 'Versatz', v, 'Güte', round(float(guete), 1))
    if guete > 12 and max(map(abs, v)) < 40: n = np.roll(n, v, (0, 1))
    r = weich(n, 60)/np.maximum(weich(a, 60), 1); g = np.clip(a*r, 0, 255)
    x = np.minimum(np.arange(N), N-1-np.arange(N)); d = np.minimum(x[:, None], x[None]).astype(np.float32); w = np.clip((d-46)/40, 0, 1)[..., None]
    e = n*w+g*(1-w); m = weich(e, 260); e = np.clip(e*(1+.8*(e.mean((0, 1))/m-1)), 0, 255)   # große helle und dunkle Stellen ausgleichen
    Image.fromarray(e.astype(np.uint8)).save(f'{T}/{neu}.png'); aus.append(e)
    print(' Mittel', e.mean((0, 1)).round(), 'alt', a.mean((0, 1)).round())   # Relief: das alte _n passt weiter
for b, z in (('strasse_blatt1_details', 'strasse_details'), ('strasse_blatt2_deckel', 'strasse_deckel')): subprocess.run([sys.executable, W+'ausschnitt.py', f'{T}/{b}.png', f'{T}/{z}.png', '2048'], check=True)
v = Image.new('RGB', (2000, 2000))
for i, e in enumerate(aus):
    k = Image.fromarray(e.astype(np.uint8)).resize((500, 500), Image.LANCZOS)
    for q in range(4): v.paste(k, (i % 2*1000+q % 2*500, i//2*1000+q//2*500))
v.save(sys.argv[2])
