# Bilder für die Aula: Ausschnitte der gekauften Blätter und selbst gezeichnete Friese (Palmetten, Mäander, Perlstab).
# ~/.cache/goettingen-1926/venv/Scripts/python.exe karte/werkstatt/gross/bilder_aula.py <Ordner mit innen_blatt3_bildnisse.png und innen_blatt4_aula.png>
import sys, os, json, math, numpy as np, cv2
from PIL import Image
Q = sys.argv[1]; Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../innen/gross/bilder'); r = np.random.default_rng(7)
def ab(im, n, g=90): im.convert('RGB').save(os.path.join(Z, f'aula_{n}.webp'), quality=g); print(n, im.size)
b = Image.open(Q + '/innen_blatt3_bildnisse.png').convert('RGB'); ab(b.resize((2304, 2304), 1), 'bildnisse', 88)
b = Image.open(Q + '/innen_blatt4_aula.png').convert('RGB'); ab(b.crop((0, 0, 2048, 2048)).resize((1536, 1536), 1), 'musen'); ab(b.crop((2064, 20, 4080, 2036)).resize((1024, 1024), 1), 'deckenfeld'); ab(b.crop((150, 2198, 1898, 3946)).resize((1024, 1024), 1), 'raute')
s = b.crop((2048, 2048, 4096, 4096)).resize((1024, 1024), 1); ab(s, 'stuckmarmor')

# ---------- Friese: 8 Streifen übereinander, waagerecht endlos. Vierfach groß gezeichnet, dann verkleinert
W, HS, F = 1024, 192, 4; bl = lambda h: np.full((HS * F, W * F, 3), h, np.float32)
WEISS, ROT, BLAU, GELB, GRUEN, CREME, WEIN, GRAU = (238, 232, 214), (176, 62, 48), (150, 172, 190), (214, 172, 74), (196, 200, 120), (236, 226, 200), (104, 30, 38), (128, 136, 146)
def relief(im, maske, farbe):
    """Weiße Stuckform mit Schatten unten rechts und heller Kante oben links"""
    m = cv2.GaussianBlur(maske.astype(np.float32) / 255, (0, 0), 1.2); sch = cv2.GaussianBlur(np.roll(m, (9, 7), (0, 1)), (0, 0), 6); im *= (1 - .45 * sch * (1 - m))[..., None]
    h = cv2.GaussianBlur(m, (0, 0), 7); gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0), cv2.Sobel(h, cv2.CV_32F, 0, 1); l = np.clip(.93 + (gx * .5 + gy) * 1.7, .72, 1.12); im[:] = im * (1 - m[..., None]) + np.array(farbe, np.float32) * l[..., None] * m[..., None]
def blatt(m, x, y, w, L, d):
    """Ein Blütenblatt ab (x,y) in Richtung w, vorn rund"""
    t = np.linspace(0, 1, 24); br = d * np.sin(np.pi * np.clip(t, 0, 1) ** 1.6 * .93 + .12); c, s_ = math.sin(w), -math.cos(w); P = [(x + c * L * u - s_ * v, y + s_ * L * u + c * v) for u, v in zip(t, br)] + [(x + c * L * u + s_ * v, y + s_ * L * u - c * v) for u, v in list(zip(t, br))[::-1]]
    for k in (-W * F, 0, W * F): cv2.fillPoly(m, [np.int32([(a + k, b_) for a, b_ in P])], 255, cv2.LINE_AA)
def schnecke(m, x, y, R, sp, d, dreh=1.6):
    t = np.linspace(0, dreh * 2 * math.pi, 70); q = R * (1 - t / t[-1] * .82); P = np.c_[x + sp * np.sin(t) * q, y - np.cos(t) * q]
    for k in (-W * F, 0, W * F): cv2.polylines(m, [np.int32(P + (k, 0))], False, 255, int(d), cv2.LINE_AA)
def palmette(m, x, y, h, n=7, weit=1.25, d=.085):
    for i in range(n): w = (i / (n - 1) - .5) * 2 * weit; blatt(m, x + math.sin(w) * h * .26, y - math.cos(w) * h * .26, w, h * .76 * (1 - .30 * abs(w / weit) ** 1.5), h * d)
    cv2.ellipse(m, (int(x), int(y)), (int(h * .13), int(h * .13)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    [schnecke(m, x + s_ * h * .26, y + h * .10, h * .17, s_, h * .055) for s_ in (-1, 1)]
def stab(im, y0, y1, f): im[int(y0 * HS * F):int(y1 * HS * F)] = f
def perlen(im, y, n, r_, f):
    m = np.zeros(im.shape[:2], np.uint8)
    for i in range(n): cv2.ellipse(m, (int((i + .5) * W * F / n), int(y * HS * F)), (int(r_ * 1.5 * HS * F), int(r_ * HS * F)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    relief(im, m, f)
def maeander(im, y0, y1, n, f):
    h = (y1 - y0) * HS * F; p = W * F / n; d = int(h * .13); m = np.zeros(im.shape[:2], np.uint8); y = y0 * HS * F + d / 2; H_ = h - d
    for i in range(-1, n + 1):
        x = i * p; Pk = [(0, 1), (0, 0), (.82, 0), (.82, .72), (.34, .72), (.34, .36), (.56, .36)]; cv2.polylines(m, [np.int32([(x + a * p, y + b_ * H_) for a, b_ in Pk])], False, 255, d); cv2.line(m, (int(x), int(y + H_)), (int(x), int(y + H_)), 255, d); cv2.line(m, (int(x), int(y + H_)), (int(x - .0 * p), int(y + H_)), 255, d); cv2.line(m, (int(x + 0), int(y + H_)), (int(x + p), int(y + H_)), 255, d)
    im[:] = np.where((m > 0)[..., None], np.array(f, np.float32), im)
S = []
def fries(grund, n, art):
    im = bl(grund); m = np.zeros(im.shape[:2], np.uint8); H_ = HS * F; p = W * F / n
    for i in range(n):
        x = (i + .5) * p
        if art == 'gross': palmette(m, x, H_ * .66, H_ * .50); schnecke(m, x + p * .5, H_ * .72, H_ * .10, 1, H_ * .035); blatt(m, x + p * .5, H_ * .70, 0, H_ * .30, H_ * .035); cv2.line(m, (int(x - p * .5), int(H_ * .83)), (int(x + p * .5), int(H_ * .83)), 255, int(H_ * .03))
        if art == 'fein': palmette(m, x, H_ * .74, H_ * .46, 7, 1.05, .07); palmette(m, x + p * .5, H_ * .30, H_ * -.0 + H_ * .24, 3, .6, .13); schnecke(m, x + p * .33, H_ * .72, H_ * .11, 1, H_ * .035); schnecke(m, x - p * .33, H_ * .72, H_ * .11, -1, H_ * .035)
        if art == 'blatt': palmette(m, x, H_ * .80, H_ * .58, 5, .85, .10)
    relief(im, m, WEISS); return im
a = fries(ROT, 6, 'gross'); stab(a, 0, .05, CREME); stab(a, .95, 1, CREME); S.append(a)                                       # 0 Palmetten auf Rot, unterer Fries
a = fries((168, 48, 50), 8, 'fein'); S.append(a)                                                                                 # 1 feiner Fries oben
a = fries(GRUEN, 9, 'blatt'); stab(a, 0, .06, GELB); S.append(a)                                                                 # 2 Blattwelle, gelbgrün
a = bl(CREME); maeander(a, .16, .84, 9, GRAU); stab(a, .0, .05, GELB); stab(a, .95, 1, GRAU); S.append(a)                         # 3 Mäander grau auf Creme
a = bl(CREME); perlen(a, .5, 14, .12, WEISS); S.append(a)                                                                         # 4 Perlstab
a = fries((138, 158, 178), 8, 'fein'); S.append(a)                                                                                # 5 Halsband der Säulen, blaugrau
a = bl(WEIN); maeander(a, .14, .86, 9, (176, 124, 70)); stab(a, .02, .07, (176, 124, 70)); stab(a, .93, .98, (176, 124, 70)); S.append(a)   # 6 Mäander braun auf Weinrot
a = bl((206, 178, 128)); m = np.zeros(a.shape[:2], np.uint8)
for i in range(14):   # 7 Eierstab
    x = int((i + .5) * W * F / 14); cv2.ellipse(m, (x, int(HS * F * .42)), (int(W * F / 14 * .30), int(HS * F * .40)), 0, 0, 360, 255, -1, cv2.LINE_AA); cv2.line(m, (int(x + W * F / 28), 0), (int(x + W * F / 28), int(HS * F * .8)), 255, 14)
relief(a, m, CREME); S.append(a)
im = np.concatenate(S); g = cv2.resize(r.random((HS * 2, W // 4)).astype(np.float32), (W * F, HS * F * 8), interpolation=cv2.INTER_CUBIC); im *= (.955 + .09 * g)[..., None]; im = cv2.resize(np.clip(im, 0, 255), (W, HS * 8), interpolation=cv2.INTER_AREA).astype(np.uint8); ab(Image.fromarray(im), 'friese', 93)
B = 'karte/innen/gross/bilder/aula_'; e = lambda n, m, g_, **k: dict(bild=B + n + '.webp', meter=m, glanz=g_, **k)
json.dump(dict(bildnisse=e('bildnisse', 0, .15, unruhe=0), musen=e('musen', 0, .08, unruhe=.05), deckenfeld=e('deckenfeld', 0, .05, unruhe=.04), raute=e('raute', 0, .05, unruhe=.04), stuckmarmor=e('stuckmarmor', 2.6, .35), fries=e('friese', 0, .08, unruhe=.04), hellmarmor=dict(bild='karte/innen/gross/bilder/marmor.webp', meter=2.2, glanz=.3, kraft=1.22)), open(os.path.join(Z, '../stoffe_aula.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
