# Rechnet das Klirren der Fensterscheiben, ganz ohne Aufnahme: python spiel/werkstatt/glas.py -> spiel/klang/glas_*.wav (braucht numpy, scipy)
import os, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'klang'); RATE = 44100
def filtern(x, art, hz): return sosfilt(butter(2, hz, art, fs=RATE, output='sos'), x)
def splitter(r, hoch, laut, dauer):
    """Ein Stück Glas klingt in mehreren schrägen Tönen, die schnell ausgehen, die hohen zuerst"""
    t = np.arange(int(dauer * 6 * RATE)) / RATE; y = np.zeros(len(t))
    for k, a in ((1, 1), (r.uniform(1.4, 1.8), .7), (r.uniform(2.2, 2.9), .5), (r.uniform(3.4, 4.3), .3)):
        if hoch * k < 17000: y += a * np.sin(2 * np.pi * hoch * k * t + r.uniform(0, 6)) * np.exp(-t / dauer * (.7 + .5 * k))
    n = int(.0015 * RATE); y[:n] += r.normal(size=n) * .6; return y * laut
for nr in range(3):
    r = np.random.default_rng(40 + nr); y = np.zeros(int(1.7 * RATE)); t = np.arange(int(.16 * RATE)) / RATE
    def dazu(x, wann): i = int(wann * RATE); x = x[:max(0, len(y) - i)]; y[i:i + len(x)] += x
    dazu(filtern(r.normal(size=len(t)), 'highpass', 1800) * np.exp(-t / .022) * 1.5, 0)            # der Schlag
    dazu(np.sin(2 * np.pi * 210 * t) * np.exp(-t / .02) * .9, 0)
    for _ in range(46): dazu(splitter(r, r.uniform(1900, 7200), r.uniform(.10, .38), r.uniform(.015, .06)), r.exponential(.045))   # die Scheibe springt
    for _ in range(38): dazu(splitter(r, r.uniform(2600, 9000), r.uniform(.04, .20), r.uniform(.02, .07)), .28 + r.gamma(2.2, .15))  # Scherben fallen auf den Boden
    y = np.tanh(filtern(y, 'highpass', 160) * .9); y[-4000:] *= np.linspace(1, 0, 4000)
    wavfile.write(os.path.join(ZIEL, f'glas_{nr}.wav'), RATE, (y / np.abs(y).max() * .85 * 32767).astype('int16')); print('glas', nr, f'{np.sqrt((y**2).mean()):.3f}')
