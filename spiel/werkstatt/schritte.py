# Rechnet Schritte mit Ledersohlen auf Pflaster und auf Dielen, ganz ohne Aufnahme: python spiel/werkstatt/schritte.py -> spiel/klang/schritt_*.wav (braucht numpy, scipy)
import os, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'klang'); RATE = 44100
def filtern(x, art, hz): return sosfilt(butter(2, hz, art, fs=RATE, output='sos'), x)
def rauschen(r, dauer, abfall, von, bis, an=.0008):
    """Kurzes Geräusch zwischen zwei Tonhöhen, das schnell ausgeht"""
    t = np.arange(int(dauer * RATE)) / RATE; y = filtern(r.normal(size=len(t)), 'bandpass', (von, bis)); y /= np.abs(y).max(); return y * np.exp(-t / abfall) * np.minimum(1, t / an)
def ton(dauer, hz, abfall, sinkt=0.):
    t = np.arange(int(dauer * RATE)) / RATE; return np.sin(2 * np.pi * (hz * t + sinkt * abfall * (1 - np.exp(-t / abfall)))) * np.exp(-t / abfall) * np.minimum(1, t / .001)
for boden in ('stein', 'holz'):
    for nr in range(5):
        r = np.random.default_rng((70 if boden == 'stein' else 90) + nr); y = np.zeros(int(.34 * RATE)); f = r.uniform(.92, 1.09)
        def dazu(x, wann, laut): i = int(wann * RATE); x = x[:len(y) - i]; y[i:i + len(x)] += x * laut
        ballen = r.uniform(.075, .100)   # erst die Ferse, dann rollt der Ballen ab
        for wann, k in ((.002, 1.), (ballen, r.uniform(.38, .55))):
            if boden == 'stein':
                dazu(rauschen(r, .10, .007, 1300 * f, 5200 * f), wann, .80 * k)          # Absatz klackt
                dazu(rauschen(r, .12, .018, 380 * f, 1500 * f), wann, .75 * k)           # Leder
                dazu(ton(.14, 105 * f, .022, 60), wann, .85 * k)                         # Gewicht
            else:
                dazu(rauschen(r, .08, .008, 700 * f, 2600 * f), wann, .42 * k)
                for hz, a, ab in ((92, 1., .055), (171, .75, .045), (294, .42, .034), (463, .22, .022)): dazu(ton(.30, hz * f * r.uniform(.97, 1.03), ab, 18), wann, a * .62 * k)   # die Diele schwingt
        dazu(rauschen(r, .09, .030, 2200, 7500, .012), ballen + .012, .13 if boden == 'stein' else .05)   # Sand unter der Sohle
        y = np.tanh(filtern(y, 'highpass', 55) * .9); y[-2600:] *= np.linspace(1, 0, 2600) ** 2
        wavfile.write(os.path.join(ZIEL, f'schritt_{boden}_{nr}.wav'), RATE, (y / np.abs(y).max() * .85 * 32767).astype('int16'))
        s = np.abs(np.fft.rfft(y)) ** 2; hz = np.fft.rfftfreq(len(y), 1 / RATE); print(boden, nr, 'laut %.3f' % np.sqrt((y ** 2).mean()), 'Schwerpunkt %d Hz' % (s @ hz / s.sum()))
