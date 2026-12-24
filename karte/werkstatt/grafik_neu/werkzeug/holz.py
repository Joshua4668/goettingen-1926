# Bretter ohne Fugen zu einem durchgehenden Holz zusammensetzen: Fugen raus, Streifen versetzen, weich verbinden
import sys, numpy as np
from PIL import Image
b=np.asarray(Image.open(sys.argv[1]).convert('RGB').crop((8,8,2040,2040))).astype(float)
l=b.mean(2)
# dunkle Fugen suchen
z=l.mean(1); print('dunkelste Zeilen', np.argsort(z)[:12])
def pfad(d):
    H,W=d.shape; c=d.copy(); w=np.zeros((H,W),int)
    for x in range(1,W):
        o=c[:,x-1]; s=np.stack([np.r_[1e9,o[:-1]],o,np.r_[o[1:],1e9]]); k=s.argmin(0); w[:,x]=k-1; c[:,x]+=s.min(0)
    y=int(c[:,-1].argmin()); p=np.zeros(W,int)
    for x in range(W-1,-1,-1): p[x]=y; y=min(max(y+w[y,x],0),H-1)
    return p,c[:,-1].min()/W
def xnaht(a,ms=range(40,420,12)):
    W=a.shape[1]; best=None
    for m in ms:
        d=((a[:,W-m:]-a[:,:m])**2).sum(2)**.5; p,w=pfad(d.T)
        if best is None or w<best[0]: best=(w,m,p)
    w,m,p=best; x=np.arange(m)[None]; t=np.clip((x-p[:,None])/16+.5,0,1)[...,None]
    r=a[:,:W-m].copy(); r[:,:m]=a[:,W-m:]*(1-t)+a[:,:m]*t; print('x-Naht',round(w,1),m); return r
grenzen=[tuple(map(int,g.split('-'))) for g in sys.argv[3].split(',')]
st=[b[a:e] for a,e in grenzen]
W0=None; st=[xnaht(s) for s in st]; W=min(s.shape[1] for s in st)
st=[np.asarray(Image.fromarray(s.astype(np.uint8)).resize((2048,s.shape[0]),Image.LANCZOS)).astype(float) for s in st]
m0=np.mean([s.mean((0,1)) for s in st],0); st=[s*(m0/s.mean((0,1))) for s in st]
def fuge(o,u,m):
    # beste waagerechte Verschiebung, dann Schnitt entlang der Maserung
    best=None
    for v in range(0,2048,32):
        q=np.roll(u,v,1); d=((o[-m:]-q[:m])**2).sum(2)**.5; p,w=pfad(d)
        if best is None or w<best[0]: best=(w,v,p)
    w,v,p=best; u=np.roll(u,v,1); y=np.arange(m)[:,None]; t=np.clip((y-p[None])/10+.5,0,1)[...,None]
    print('Fuge',round(w,1),'versetzt',v); return np.concatenate([o[:-m],o[-m:]*(1-t)+u[:m]*t,u[m:]],0)
m=90; a=fuge(fuge(st[0],st[1],m),st[2],m)
# oben und unten schliessen (ohne Verschiebung, sonst passt es nicht mehr)
d=((a[-m:]-a[:m])**2).sum(2)**.5; p,w=pfad(d); y=np.arange(m)[:,None]; t=np.clip((y-p[None])/10+.5,0,1)[...,None]
k=a[-m:]*(1-t)+a[:m]*t; a=np.concatenate([k,a[m:-m]],0); print('Schluss',round(w,1),a.shape)
r=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).resize((2048,2048),Image.LANCZOS)
# kachel.py schneidet 8 Pixel ab; hier schon nahtlos, deshalb direkt ablegen
r.save(sys.argv[2])
