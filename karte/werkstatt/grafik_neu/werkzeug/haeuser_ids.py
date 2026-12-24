# Lässt eine geänderte Kopie von bauen.py laufen, die zu jeder Ecke merkt, zu welchem Haus sie gehört. Ändert nichts im Spiel. Dauert rund 14 Minuten.
# Nur nach einem Neubau der Kacheln nötig. Aufruf im Spielordner mit dem Python der Werkstatt: ~/.cache/goettingen-1926/venv/Scripts/python.exe -X utf8 haeuser_ids.py <leerer Ordner>
# Danach: godot --headless ... haeuser_ecken.gd -- <ordner>, dann haeuserkarte.py <texturen_neu> <ordner> <ordner>
import os, shutil, subprocess, sys
Z = os.path.abspath(sys.argv[1]); C = os.path.expanduser('~/.cache/goettingen-1926')
for o in ('gen', 'geo_in', 'recherche', 'fonts'): shutil.copytree(f'{C}/{o}', f'{Z}/{o}', dirs_exist_ok=True)
shutil.copytree('karte/werkstatt/geo_in', f'{Z}/geo_in', dirs_exist_ok=True)
s = open(f'{Z}/geo_in/bauen.py', encoding='utf8').read()
def r(a, b):
    global s
    assert s.count(a) == 1, 'Stelle in bauen.py hat sich geändert: '+a; s = s.replace(a, b)
r("def tri(k,mat,P,N,U,C): S[k]", "AKT=[0]; HID={}\ndef tri(k,mat,P,N,U,C):\n    C=np.asarray(C,float)+[10.*AKT[0],0,0]\n    S[k]")
r("    if T['nr'] in BEGEHBAR: OFFEN,SPAET=[],[]\n", "    AKT[0]=HID.setdefault(T['id'],len(HID)+1)\n    if T['nr'] in BEGEHBAR: OFFEN,SPAET=[],[]\n")
r("johannis(); jacobi();", """AKT[0]=0
import pickle as _pk; _pk.dump([dict(id=T['id'],nr=HID.get(T['id'],0),fp=T['fp'],kirche=T['kirche'],area=T['fp'].area,**{q:T['st'].get(q) for q in('typ','art','holz','mat','klein','name')},plan=bool(T['st'].get('plan'))) for T in TEILE],open('../haeuser_ids.pkl','wb'))
johannis(); jacobi();""")
r("        P,N,U,C=v; a=np.round(np.c_[P,N,U,C],4);", "        P,N,U,C=v; C=np.array(C,float); q_=np.floor(C[:,0]/10+1e-6); C[:,0]-=10*q_; IDS[(k,mat)]=np.round(np.c_[P[:,0],P[:,2],-P[:,1],N[:,0],N[:,2],-N[:,1],U,C,q_],4); continue\n        a=np.round(np.c_[P,N,U,C],4);")
r("C4=np.array([[1,0,0],[0,0,1],[0,-1,0]]);", "IDS={}; C4=np.array([[1,0,0],[0,0,1],[0,-1,0]]);")
s = s[:s.index("gs=collections.defaultdict(list); echt=")]+"_pk.dump({k:np.unique(v,axis=0).astype(np.float32) for k,v in IDS.items()},open('../ids.pkl','wb')); print('FERTIG'); sys.exit()\n"
open(f'{Z}/geo_in/bauen.py', 'w', encoding='utf8').write(s)
subprocess.run([sys.executable, 'bauen.py'], cwd=f'{Z}/geo_in', check=True, env={**os.environ, 'PYTHONUTF8': '1', 'AUSGABE': '../gen/stadt_out', 'BAUTEILE': '../gen/stadt_module.glb'})
