# Rechnet das Schnattern der Gans, ganz ohne Aufnahme: python spiel/werkstatt/schnattern.py -> spiel/klang/gans_*.wav (braucht numpy, scipy)
import os, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'klang'); RATE = 44100
def band(x, von, bis): return sosfilt(butter(2, (von, bis), 'bandpass', fs=RATE, output='sos'), x)
def ruf(r, dauer, tief, hoch, kipp):
    """Ein Ruf: beginnt heiser und tief, kippt nach oben und fällt am Ende ab"""
    t = np.arange(int(dauer * RATE)) / RATE; u = t / dauer
    hz = tief + (hoch - tief) / (1 + np.exp(-(u - kipp) * 38)) - hoch * .16 * np.clip((u - .62) / .38, 0, 1) ** 2
    hz = hz * (1 + .012 * np.sin(2 * np.pi * 31 * t) + .010 * np.cumsum(r.normal(size=len(t))) / np.sqrt(len(t)))
    p = np.cumsum(hz) / RATE; saege = 2 * (p % 1) - 1; puls = np.where(p % 1 < .22, 1., -.28)   # Stimmkopf
    rau = r.normal(size=len(t)) * (.5 + .5 * np.sin(2 * np.pi * p)) * (.55 - .30 * np.clip(u / .3, 0, 1))
    q = .55 * saege + .6 * puls + .5 * rau
    y = 1.0 * band(q, 480, 900) + 1.5 * band(q, 1050, 1500) + .85 * band(q, 2300, 3100) + .22 * band(q, 3600, 5200)   # lange Kehle, enger Schnabel
    h = np.minimum(1, t / .012) * np.clip((dauer - t) / (dauer * .30), 0, 1) ** 1.3 * (1 - .28 * np.exp(-((u - kipp) / .05) ** 2))
    return y / np.abs(y).max() * h
for nr, rufe in enumerate((((0, .27, 330, 560, .28, 1),), ((0, .19, 350, 600, .25, .8), (.25, .30, 320, 545, .30, 1)), ((0, .34, 300, 520, .22, 1),), ((0, .15, 370, 610, .3, .7), (.19, .15, 360, 590, .3, .85), (.39, .28, 330, 565, .26, 1)), ((0, .22, 345, 640, .2, 1), (.27, .20, 335, 600, .25, .7)))):
    r = np.random.default_rng(1926 + nr); y = np.zeros(int((max(a + d for a, d, *_ in rufe) + .12) * RATE))
    for wann, dauer, tief, hoch, kipp, laut in rufe: x = ruf(r, dauer, tief, hoch, kipp) * laut; i = int(wann * RATE); y[i:i + len(x)] += x
    e = int(.031 * RATE); y[e:] += y[:-e] * .10; y = np.tanh(y * 1.5); y[-800:] *= np.linspace(1, 0, 800)
    wavfile.write(os.path.join(ZIEL, f'gans_{nr}.wav'), RATE, (y / np.abs(y).max() * .85 * 32767).astype('int16')); s = np.abs(np.fft.rfft(y)) ** 2; f = np.fft.rfftfreq(len(y), 1 / RATE); print(nr, '%.2f s' % (len(y) / RATE), 'Schwerpunkt %d Hz' % (s @ f / s.sum()))
