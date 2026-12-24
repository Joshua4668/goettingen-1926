# Schneidet und mischt die Geräusche der Waffe: python spiel/werkstatt/klang.py -> spiel/klang/*.wav (braucht numpy, scipy, imageio-ffmpeg)
# Die Rohaufnahmen in klang_roh/ sind am 24.12.2026 mit einem Klanggenerator (ElevenLabs Sound Effects über WaveSpeed) entstanden, keine fremden Aufnahmen.
import os, subprocess, numpy as np, imageio_ffmpeg
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
HIER = os.path.dirname(os.path.abspath(__file__)); ZIEL = os.path.join(HIER, '..', 'klang'); RATE = 44100

def roh(name):
    b = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-i', os.path.join(HIER, 'klang_roh', name + '.mp3'), '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, 'float32').astype(float)
def schnitt(x, von, dauer, weg=.05):
    """Ausschnitt mit kurzem Ein- und weichem Ausblenden"""
    y = x[int(von * RATE):int((von + dauer) * RATE)].copy(); a = int(.001 * RATE); e = int(weg * RATE); y[:a] *= np.linspace(0, 1, a); y[-e:] *= np.linspace(1, 0, e) ** 2; return y
def anschlag(x, von, bis):
    """Zeitpunkt, an dem es zwischen von und bis laut wird, eine Spur davor"""
    a = np.abs(x[int(von * RATE):int(bis * RATE)]); return max(0., von + np.argmax(a > .25 * a.max()) / RATE - .003)
def knallpunkt(x, von, bis):
    """Der eigentliche Knall: dort, wo die hohen Töne am stärksten einsetzen. Davor liegt in der Aufnahme noch ein Vorgeräusch."""
    h = np.sqrt(np.convolve(filtern(x, 'highpass', 2000)[int(von * RATE):int(bis * RATE)] ** 2, np.ones(88) / 88, 'same')); return von + np.argmax(h > .6 * h.max()) / RATE - .001
def filtern(x, art, hz): return sosfilt(butter(2, hz, art, fs=RATE, output='sos'), x)
def mischen(*teile):
    """Teile aus (Klang, Lautstärke, Beginn)"""
    y = np.zeros(max(int(b * RATE) + len(x) for x, _, b in teile))
    for x, laut, b in teile: i = int(b * RATE); y[i:i + len(x)] += x / np.abs(x).max() * laut
    return y
def speichern(name, x, spitze):
    x = x / np.abs(x).max() * spitze; wavfile.write(os.path.join(ZIEL, name + '.wav'), RATE, (x * 32767).astype('int16')); print(f'{name:12} {len(x) / RATE:.2f} s')

s = roh('schuss'); klack = roh('spannen'); t = np.arange(int(.20 * RATE)) / RATE
for i, (von, bis, dauer, tief) in enumerate(((.0, .12, .40, 88), (.60, .75, .43, 82), (.0, .12, .34, 95))):
    knall = schnitt(s, knallpunkt(s, von, bis), dauer, .22); wumms = np.sin(2 * np.pi * (tief * t + 1.6 * (1 - np.exp(-t * 60)))) * np.exp(-t * 22)
    riss = filtern(np.random.default_rng(i).normal(size=int(.06 * RATE)) * np.exp(-np.arange(int(.06 * RATE)) / RATE / .009), 'highpass', 1100)   # scharfer Anschlag, fehlt in der Aufnahme
    y = mischen((riss, .7, 0), (np.tanh(knall / np.abs(knall).max() * 2.2), 1., 0), (wumms, .55, 0), (filtern(schnitt(klack, anschlag(klack, .28, .36), .10), 'highpass', 900), .10, .055))
    speichern(f'schuss_{i}', np.tanh(y * 1.1), .92)
h = roh('hall'); speichern('hall', filtern(schnitt(h, .06, 1.6, 1.2), 'highpass', 90), .5)
k = roh('klatsch')
for i, von in enumerate((.40, 1.12, 1.74, 2.55, 3.18)): speichern(f'klecks_{i}', schnitt(filtern(k, 'highpass', 170), anschlag(k, von, von + .2), .30, .15), .8)
x = roh('leer'); speichern('leer', schnitt(x, anschlag(x, .70, .85), .16), .55)
x = roh('raus'); speichern('trommel_raus', schnitt(x, .30, .45, .15), .7)
x = roh('rein'); speichern('trommel_rein', schnitt(x, .82, .42, .15), .8)
speichern('spannen', schnitt(klack, .03, .55, .15), .75)
