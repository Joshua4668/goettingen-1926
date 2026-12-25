# Macht aus dem gemalten Blatt von WaveSpeed das Sammelbild für Fässer, Kisten, Bänke, Obst und Bücher: python krambild.py texturen_neu/kram_blatt.png karte/material
# 4 x 4 Felder, Reihenfolge wie KRAM in geo.py. Braucht numpy, scipy und Pillow, nur nötig, wenn sich das Blatt ändert.
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d
blatt, ziel = sys.argv[1:3]; a = np.asarray(Image.open(blatt).convert('RGB').resize((4096, 4096))).astype(np.float32); F = 1024; relief = np.zeros((2048, 2048, 3), np.float32)
GLATT = {0, 8, 5}   # Dauben und Rinde laufen um das Fass herum: gemalte Schatten am Feldrand ausgleichen, sonst sieht man die Wiederholung
RUND = {9, 10, 11}  # Obst: weniger gemaltes Glanzlicht
for i in range(16):
    y, x = i // 4 * F, i % 4 * F; f = a[y:y + F, x:x + F].copy()
    if i in GLATT: h = gaussian_filter1d(f.mean((0, 2)), 90, mode='nearest'); f *= np.clip(h.mean() / h, .7, 1.7)[None, :, None]
    if i in RUND: h = gaussian_filter(f.mean(2), 60); f *= np.clip((h.mean() / h) ** .6, .6, 1.5)[..., None]
    a[y:y + F, x:x + F] = np.clip(f, 0, 255)
    l = np.asarray(Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).convert('L').resize((512, 512), Image.LANCZOS)).astype(np.float32) / 255
    h = .5 * gaussian_filter(l, 1) + 1.2 * gaussian_filter(l, 2.5) + 1.2 * gaussian_filter(l, 6); k = 1.2 if i in RUND else 3.2
    dy, dx = np.gradient(h); n = np.stack([-dx * k, dy * k, np.ones_like(dx)], 2); relief[y // 2:y // 2 + 512, x // 2:x // 2 + 512] = n / np.linalg.norm(n, axis=2, keepdims=True)
Image.fromarray(a.astype(np.uint8)).save(f'{ziel}/kram.webp', quality=92, method=6)
Image.fromarray(((relief * .5 + .5) * 255).astype(np.uint8)).save(f'{ziel}/kram_n.webp', quality=94, method=6)
