# Zeigt je Tür, wie hoch der Boden davor liegt (Kollision der gebauten Stadt): b von -5 bis +0,6 m in der Türachse. Zum Prüfen, ob man ohne Stufe hineinkommt.
import json, struct, os, numpy as np
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'
def glb(f, was):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a['componentType']]; k = {'VEC3': 3, 'SCALAR': 1}[a['type']]; return np.frombuffer(B, t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    return np.concatenate([acc(p['attributes']['POSITION'])[acc(p['indices']).ravel()].reshape(-1, 3, 3) for d in j['nodes'] if was in d.get('name', '') and 'mesh' in d for p in j['meshes'][d['mesh']]['primitives']])
O = json.load(open(R + '/innen/gross/orte.json', encoding='utf8')); K = {}
for n, o in O.items():
    if n == 'rathaus': continue
    o0 = np.array(o['o']); e1 = np.array([o['e1'][0], 0, o['e1'][1]]); hin = -np.cross(e1, [0, 1, 0])
    for t in o['tueren']:
        z = []
        for b in (-5, -4, -3, -2.5, -2, -1.5, -1, -.6, -.3, 0, .3, .6):
            p = o0 + e1 * t['a'] + hin * (t.get('b', 0) + b); h = []
            for kx in {int(p[0] // 80), int((p[0]) // 80)}:
                f = f'{R}/stadt/kacheln/k_{int(p[0] // 80)}_{int(-p[2] // 80)}.glb'
                if f not in K: K[f] = glb(f, 'kollision')
                T = K[f]; q = T[:, :, [0, 2]] - p[[0, 2]]; c = lambda i, j: q[:, i, 0] * q[:, j, 1] - q[:, i, 1] * q[:, j, 0]; w = np.stack([c(1, 2), c(2, 0), c(0, 1)], 1); s = w.sum(1); m = (np.abs(s) > 1e-6) & ((w * np.sign(s)[:, None]) >= 0).all(1); y = (T[m][:, :, 1] * w[m]).sum(1) / s[m] - o0[1]; h += [v for v in y if v < t['z'] + 1.9]
            z.append(round(float(max(h)), 2) if h else None)
        print(f'{n:11} Türboden {t["z"]:.2f}:', z)
