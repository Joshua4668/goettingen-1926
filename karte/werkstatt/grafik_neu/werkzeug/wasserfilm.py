# Setzt die Bildfolgen aus wasser_film.gd zu einem kleinen GIF und einem MP4 zusammen.
# python wasserfilm.py <filmordner> <ziel ohne Endung> <Nummern der Orte, z. B. 0,2,3>
import sys, glob, subprocess, imageio_ffmpeg
from PIL import Image
o, z, nr = sys.argv[1:4]; B = [p for n in nr.split(',') for p in sorted(glob.glob(f'{o}/o{n}_*.jpg'))]
open(o+'/liste.txt', 'w').write(''.join(f"file '{p.replace(chr(92), '/').split('/')[-1]}'\nduration 0.0667\n" for p in B))
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', o+'/liste.txt', '-vf', 'fps=15,format=yuv420p', '-c:v', 'libx264', '-crf', '24', z+'.mp4'], check=True)
Q = [Image.open(p).resize((560, 315), Image.LANCZOS) for p in B[::2]]; Q = [q.quantize(128, dither=Image.Dither.NONE) for q in Q]; Q[0].save(z+'.gif', save_all=True, append_images=Q[1:], duration=133, loop=0, optimize=True)
