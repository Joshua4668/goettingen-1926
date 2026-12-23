import numpy as np, cv2
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFont
import glob,subprocess
S=1024; rng=np.random.default_rng(7)
yy,xx=np.mgrid[0:S,0:S].astype(np.float32)
def noise(sx,sy=None,seed=0,oct=1):
    sy=sy or sx; out=np.zeros((S,S),np.float32); a=1;t=0
    r=np.random.default_rng(seed)
    for o in range(oct):
        nx,ny=min(S,sx<<o),min(S,sy<<o)
        g=r.random((ny,nx),dtype=np.float32); g=np.pad(g,2,mode='wrap')
        fx=(xx+.5)*nx/S-.5+2; fy=(yy+.5)*ny/S-.5+2
        out+=a*cv2.remap(g,fx,fy,cv2.INTER_CUBIC); t+=a;a*=.5
    return out/t
def ss(a,b,x): 
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def cells(nx,ny,jit,shift=.5,warp=6,seed=1):
    r=np.random.default_rng(seed); P=[]
    for j in range(ny):
        for i in range(nx):
            P.append(((i+.5+shift*(j%2)+r.uniform(-jit,jit))/nx%1,(j+.5+r.uniform(-jit,jit)*.7)/ny))
    P=np.array(P); asp=nx/ny
    Q=np.concatenate([P+[a,b] for a in(-1,0,1) for b in(-1,0,1)]); ids=np.tile(np.arange(len(P)),9)
    wx=(noise(12,seed=seed+5)-.5)*warp/S; wy=(noise(12,seed=seed+6)-.5)*warp/S
    pts=np.stack([(xx/S+wx)*nx,(yy/S+wy)*ny],-1).reshape(-1,2)
    d,i=cKDTree(Q*[nx,ny]).query(pts,k=2,workers=-1)
    return ids[i[:,0]].reshape(S,S),(d[:,1]-d[:,0]).reshape(S,S).astype(np.float32),len(P)
def wrapf(f,img,p=32):
    a=cv2.copyMakeBorder(img,p,p,p,p,cv2.BORDER_WRAP); return f(a)[p:-p,p:-p]
def paint(c,size=5):
    u=(np.clip(c,0,1)*255).astype(np.uint8)
    return wrapf(lambda a:cv2.xphoto.oilPainting(a,size,1),u)
def save(name,c,h,strength,rough=None,size=5):
    Lh=wrapf(lambda a:cv2.GaussianBlur(a,(0,0),2.2),h)
    gx=np.roll(Lh,-3,1)-np.roll(Lh,3,1); gy=np.roll(Lh,-3,0)-np.roll(Lh,3,0)
    lit=np.clip((gx+gy)*-1.0,-.35,.35)      # gemalte Lichtkante oben links
    c=c*(1+lit[...,None]*np.array([.9,.8,.65])*-1.3)
    p=paint(c,size); cv2.imwrite(f'tex/{name}.png',p[...,::-1])
    nx=-(gx)*strength; ny=(gy)*strength; n=np.dstack([nx,ny,np.ones_like(nx)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    cv2.imwrite(f'tex/{name}_n.png',((n*.5+.5)*255).astype(np.uint8)[...,::-1])
def pal(cols,idx,n,var=.06,seed=3):
    r=np.random.default_rng(seed); cols=np.array(cols)/255.
    pc=cols[r.integers(0,len(cols),n)]*(1+r.normal(0,var,(n,1)))+r.normal(0,.012,(n,3)); return pc[idx].astype(np.float32)
nz=noise(6,seed=11,oct=5); fine=noise(48,seed=12,oct=3)
# Kopfsteinpflaster
i,e,n=cells(11,11,.24,seed=2,warp=16); h=ss(.03,.42,e)
c=pal([(150,138,122),(168,150,126),(134,128,122),(156,142,132),(178,158,130),(126,124,126)],i,n,.09)
c*=(.86+.22*nz+.05*fine)[...,None]; j=1-ss(.05,.16,e); moss=ss(.5,.68,noise(5,seed=21,oct=3))
jc=np.array([.36,.29,.29])*(1-moss[...,None])+np.array([.27,.30,.14])*moss[...,None]
c=c*(1-j[...,None])+jc*j[...,None]; save('pflaster',c,h+.12*fine,3.2)
# Bruchstein
i,e,n=cells(7,13,.30,seed=4,warp=22); h=ss(.02,.26,e)
c=pal([(214,190,146),(200,174,130),(222,202,162),(190,164,124),(206,180,150),(196,182,150)],i,n,.07)
c*=(.88+.20*nz+.04*fine)[...,None]; j=(1-ss(.04,.13,e))[...,None]; c=c*(1-j)+np.array([.60,.50,.44])*j; save('bruchstein',c,h+.18*fine,2.6)
# Quader (roter Sandstein)
def ashlar(nx,ny,cols,name,joint=.05,st=2.4,jc=(.40,.28,.22),seed=8):
    row=np.floor(yy/S*ny).astype(int); ox=(row%2)*.5; wob=(noise(9,seed=31)-.5)*.10
    u=xx/S*nx+ox+wob; v=yy/S*ny+wob*.6; col=np.floor(u).astype(int)%nx; row=np.floor(v).astype(int)%ny
    fu=u%1; fv=v%1; e=np.minimum(np.minimum(fu,1-fu)*ny/nx*1.0*(nx/ny)*1.6,np.minimum(fv,1-fv)); idx=row*nx+col
    h=ss(0,.16,e); c=pal(cols,idx,nx*ny,.07,seed); c*=(.88+.20*nz+.04*fine)[...,None]; j=(1-ss(joint*.5,joint*1.4,e))[...,None]
    c=c*(1-j)+np.array(jc)*j; save(name,c,h+.12*fine,st)
ashlar(4,8,[(222,178,148),(212,164,134),(230,190,160),(206,156,130),(226,184,156)],'sandstein',jc=(.56,.42,.34))
ashlar(5,5,[(166,154,140),(156,146,134),(176,162,142),(150,142,134)],'platten',jc=(.42,.36,.34),seed=9)
# Putz (hell, wird per Vertexfarbe getönt)
st=noise(5,60,seed=41,oct=3); br=noise(26,10,seed=42,oct=3)
c=np.ones((S,S,3),np.float32)*(.86+.10*np.round(noise(5,8,seed=45)*4)/4+.06*br+.06*nz)[...,None]; stain=ss(.56,.78,noise(4,seed=44,oct=4))[...,None]
c=c*(1-stain*.13*np.array([.6,1,1.5])); c=wrapf(lambda a:cv2.GaussianBlur(a,(0,0),3.),c.astype(np.float32)); save('putz',c,.25*br+.3*nz,1.0,size=7)
# Holz, Maserung entlang U
g=noise(3,32,seed=51); wob=noise(4,6,seed=55); b_=noise(2,26,seed=56)
g=np.clip((g-.5)*1.5+.5,0,1); st_=np.floor(g*4); fr_=g*4-st_; band=(st_+ss(.30,.70,fr_))/4      # vier Stufen, weiche Kante
to=np.clip((b_-.5)*2.6,-1,1)[...,None]
c=np.ones((S,S,3),np.float32)*(.80+.17*band+.05*(wob-.5))[...,None]; c*=1+to*np.array([.030,-.010,-.055])
cr=np.zeros((S,S),np.float32); li=cr.copy(); r_=np.random.default_rng(57)
for q in range(3):
    x0,y0,L_=r_.uniform(0,S),(q+.5)*S/3+r_.uniform(-60,60),r_.uniform(130,240); dx=(xx-x0+S/2)%S-S/2; ym=y0+9*np.sin(dx/70+q); br_=5.5*np.clip(1-(dx/L_*2)**2,0,1)**.5; dy=(yy-ym+S/2)%S-S/2; cr=np.maximum(cr,(np.abs(dy)<br_)*1.); li=np.maximum(li,((dy>br_)&(dy<br_+5)&(np.abs(dx)<L_/2))*1.)
cr=cv2.GaussianBlur(cr.astype(np.float32),(0,0),1.1)[...,None]; li=cv2.GaussianBlur(li.astype(np.float32),(0,0),1.2)[...,None]
c=c*(1-cr)+np.array([.36,.27,.30])*cr; c*=1+.12*li; g2=g
save('holz',c,.55*band-.8*cr[...,0],1.1,size=4)
# Biberschwanz: 8x4
nx,ny=8,4; v=yy/S*ny; row=np.floor(v).astype(int); fv=v-row; u=xx/S*nx+(row%2)*.5; col=np.floor(u).astype(int)%nx; fu=u%1-.5
bot=1-.34*(fu*2)**2; insr=ss(0,.05,bot-fv); inss=ss(.0,.06,.5-np.abs(fu)); ins=insr*(.55+.45*inss); idx=row*nx+col
gru=np.array([0,0,0,1,1,1,2,2, 3,3,1,1,1,0,0,3, 2,2,2,0,0,3,3,3, 1,1,3,3,0,0,2,2])[idx]; aus=np.isin(idx,[5,19,26])
c=pal([(206,112,76),(188,96,68),(214,128,86),(176,92,72)],gru,4,.0,5)*(1+(np.random.default_rng(6).normal(0,.035,32)[idx]))[...,None]*np.where(aus,np.where(idx==19,1.16,.84),1.)[...,None]
c*=(.86+.20*nz+.05*fine)[...,None]; c*=(.82+.30*fv)[...,None]; c=c*ins[...,None]+np.array([.30,.18,.19])*(1-ins[...,None]); save('ziegel',c,ins*(.6+.4*fv)+.08*fine,3.)
c2=c.mean(2,keepdims=True)*np.array([.95,1.03,1.16])*1.05; save('schiefer',c2,ins*(.6+.4*fv)+.08*fine,2.4)
# glatter Werkstein
bl=noise(9,seed=71,oct=4); c=np.array([1.0,.91,.82])*(.86+.18*bl+.08*nz)[...,None]; pit=ss(.70,.80,noise(40,seed=72,oct=2))[...,None]; c*=1-.14*pit
save('stein',c,.45*bl+.2*fine-.25*pit[...,0],1.8,size=7)
# Metall/Stoff neutral
c=np.ones((S,S,3),np.float32)*(.80+.2*nz+.12*(fine-.5))[...,None]; save('neutral',c,.3*nz+.2*fine,1.)
# Gras
gr=noise(60,90,seed=81,oct=3); gb=noise(7,seed=82,oct=4); tuft=ss(.50,.72,noise(34,46,seed=83,oct=2))
c=np.array([.34,.44,.17])*(1-gb[...,None])+np.array([.56,.60,.26])*gb[...,None]; c=c*(.74+.42*gr)[...,None]*(1+.16*tuft[...,None]); bl=ss(.80,.86,noise(70,seed=84))[...,None]; c=c*(1-bl*.5)+np.array([.86,.82,.55])*bl*.5
save('gras',c,.5*gr+.4*tuft,1.6)
ashlar(6,16,[(176,92,68),(160,80,60),(188,104,78),(148,74,58),(170,98,80)],'backstein',st=2.0,jc=(.72,.66,.58),seed=14)
ashlar(6,16,[(226,192,140),(214,178,126),(232,204,156),(206,170,122),(220,186,142)],'klinker',st=1.6,jc=(.80,.72,.60),seed=15)
# Schnitzband: Zahnschnitt, Taustab, Rosetten; wird getönt
u=xx/S*8; v=yy/S*2; fu=u%1-.5; fv=v%1
c=np.full((S,S),.74,np.float32); hh=np.full((S,S),.5,np.float32)
rr=np.hypot(fu,(fv-.5)*.5*2); an=np.arctan2((fv-.5),fu); pet=.27+.05*np.cos(an*8); ro=ss(0,.03,pet-rr); c=c+ro*(.22+.10*np.cos(an*8)); c-=ss(0,.03,.07-rr)*.25; hh+=ro*.4
ta=(np.abs(fv-.10)<.055); c=np.where(ta,.66+.26*ss(.3,.7,.5+.5*np.sin((u*4+fv*8)*2*np.pi)),c); za=(np.abs(fv-.90)<.055); c=np.where(za,np.where((u*6)%1<.5,.98,.50),c)
kr=np.abs(np.abs(fv-.5)-.33)<.018; c=np.where(kr,.48,c); c*=(.88+.2*g)
save('schnitz',np.repeat(c[...,None],3,2)*np.array([1,.99,.96]),hh+.2*g+.3*c,1.8,size=3)
# Reihenpflaster und Segmentbogen
BA=[(142,140,146),(150,148,148),(134,132,142),(160,152,144),(148,138,134)]
ashlar(9,14,BA,'reihen',joint=.10,st=2.4,jc=(.36,.31,.32),seed=21)
def bogen():
    global xx,yy
    x0,y0=xx,yy; f=(x0/S*2)%1; yy=(y0+S*.115*(1-(2*f-1)**2)*1.35)%S
    ashlar(20,20,[(150,146,146),(158,152,144),(140,138,144),(166,156,144),(152,142,134)],'bogen',joint=.12,st=2.2,jc=(.37,.32,.33),seed=22); xx,yy=x0,y0
bogen()
# Asphalt mit Flicken und Spuren, Kies
fl=ss(.60,.63,noise(3,seed=91,oct=2)); fk=ss(.62,.64,noise(4,seed=92,oct=1)); ri=np.abs(noise(5,seed=93,oct=4)-.5); 
c=np.array([.47,.455,.44])*(.80+.30*nz+.14*fine)[...,None]; c*=(1-.16*fl)[...,None]; c=c*(1-fk[...,None]*.12*np.array([.6,1,1.6])); c*=(1-.35*(1-ss(.004,.012,ri))*ss(.45,.6,noise(3,seed=94)))[...,None]
save('asphalt',c,.25*nz+.25*fine-.2*fl,1.3,size=7)
i2,e2,n2=cells(46,46,.4,seed=95,warp=6); kh=ss(.05,.4,e2); c=pal([(196,176,140),(178,158,124),(210,192,158),(160,142,114)],i2,n2,.07)*(.80+.26*nz)[...,None]; c*=(.78+.24*kh)[...,None]; save('kies',c,.5*kh+.2*nz,1.5,size=4)
# Rauschbilder für den Himmel-Shader
def zell(n,seed):
    r=np.random.default_rng(seed); P=np.stack(np.meshgrid(np.arange(n),np.arange(n)),-1).reshape(-1,2)+.5+r.uniform(-.42,.42,(n*n,2)); Q=np.concatenate([P+[a*n,b*n] for a in(-1,0,1) for b in(-1,0,1)]); d,_=cKDTree(Q).query(np.stack([xx/S*n,yy/S*n],-1).reshape(-1,2),workers=-1); return 1-np.clip(d.reshape(S,S)/.75,0,1)
bz=.6*zell(8,1)+.28*zell(16,2)+.12*zell(32,3); bz=(bz-bz.min())/(bz.max()-bz.min()); cv2.imwrite('tex/ballen.png',cv2.resize((bz*255).astype(np.uint8),(512,512),interpolation=cv2.INTER_AREA))
pz=noise(6,14,seed=61,oct=4); pz=np.clip((pz-.5)*1.7+.5,0,1); cv2.imwrite('tex/pinsel.png',cv2.resize((pz*255).astype(np.uint8),(512,512),interpolation=cv2.INTER_AREA))
# Himmel
W,H=2048,1024; az=np.linspace(0,1,W,endpoint=False,dtype=np.float32); el=np.linspace(np.pi/2,-np.pi/2,H,dtype=np.float32)
AZ,EL=np.meshgrid(az,el); r=np.random.default_rng(3); 
def cl(off):
    o=np.zeros((H,W),np.float32);a=1;t=0
    for k in range(6):
        nx,ny=7<<k,9<<k; g=np.random.default_rng(100+k).random((ny,nx),dtype=np.float32); g=np.pad(g,((2,2),(2,2)),mode='wrap')
        fx=((AZ)*nx)%nx+1.5; fy=(((1-np.sin(np.clip(EL,0,2)))**.8*1.0+off)*ny)%ny+1.5
        o+=a*cv2.remap(g,fx.astype(np.float32),fy.astype(np.float32),cv2.INTER_CUBIC);t+=a;a*=.52
    return o/t
d=cl(0); d2=cl(.035); up=np.clip(np.sin(EL),0,1)[...,None]
sky=np.array([.98,.86,.66])*(1-up)**5+(1-(1-up)**5)*(np.array([.50,.74,.90])*(1-up)+np.array([.17,.42,.74])*up)
m=ss(.52,.62,d)*ss(.02,.16,up[...,0]); sh=np.clip((d2-d)*4+.55+(d-.52)*-1.2,0,1)[...,None]
cc=np.array([.70,.70,.80])*(1-sh)+np.array([1.0,.95,.86])*sh; sky=sky*(1-m[...,None])+cc*m[...,None]
sky=np.where(EL[...,None]<0,np.array([.50,.44,.36]),sky)
q=cv2.GaussianBlur((np.clip(sky,0,1)*255).astype(np.uint8),(0,0),1.2); q=cv2.resize(q,(4096,2048),interpolation=cv2.INTER_CUBIC); q=cv2.xphoto.oilPainting(q,6,1); cv2.imwrite('tex/himmel.png',cv2.GaussianBlur(q,(0,0),1.1)[...,::-1])
# Schilder-Atlas 4x4 à 512x256
fr=[f for f in glob.glob('/usr/share/fonts/**/*',recursive=True) if 'raktur' in f and f.endswith(('ttf','otf'))]
FR=fr[0] if fr else '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'; SE='/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-Bold.ttf'
A=Image.new('RGB',(2048,2048),(200,190,170)); D=ImageDraw.Draw(A)
def sign(k,lines,bg,fg,font=FR,border=True):
    x,y=(k%4)*512,(k//4)*256; D.rectangle([x,y,x+511,y+255],fill=bg)
    if border: D.rectangle([x+12,y+12,x+499,y+243],outline=fg,width=6)
    n=len(lines); H=196/n
    for q,t in enumerate(lines):
        s=int(H*.95)
        while True:
            f=ImageFont.truetype(font,s); b=D.textbbox((0,0),t,font=f)
            if b[2]-b[0]<440 and b[3]-b[1]<H*.9: break
            s-=2
        D.text((x+256-(b[0]+b[2])/2,y+30+H*(q+.5)-(b[1]+b[3])/2),t,font=f,fill=fg)
G=(232,196,110)
sign(0,['Bäckerei'],(74,42,28),G); sign(1,['Colonialwaren'],(28,62,52),G); sign(2,['Café am Markt'],(110,30,28),G); sign(3,['Buchhandlung'],(34,44,74),G)
sign(4,['Uhren'],(30,30,32),G); sign(5,['Tabak & Zigarren'],(88,54,24),G); sign(6,['Apotheke'],(236,226,200),(120,26,24)); sign(7,['Ratskeller'],(58,36,26),G)
sign(8,['Das Erklettern des','Marktbrunnens ist','bei Strafe verboten!','Der Magistrat, 1926'],(236,230,210),(24,40,84),SE)
sign(9,['Hüte','& Mützen'],(200,150,60),(50,24,18)); sign(10,['Tanztee','Sonnabend 5 Uhr'],(196,64,40),(250,236,200)); sign(11,['Varieté'],(24,60,80),(244,200,90))
sign(12,['Vortrag','Atom & Quantum'],(236,220,180),(30,30,40)); sign(13,['Konzert','im Stadtpark'],(60,90,60),(244,232,200)); sign(14,['Frische Eier'],(240,228,196),(120,50,30)); sign(15,['Schuhmacher'],(40,30,24),G)
a=np.array(A); a=cv2.xphoto.oilPainting(a,2,1); Image.fromarray(a).resize((1024,1024),Image.LANCZOS).save('tex/schilder.png')
# Kontaktabzug
T=[cv2.resize(cv2.imread(f'tex/{k}.png'),(400,400)) for k in['pflaster','bruchstein','sandstein','platten','putz','holz','ziegel','schilder']]
s=np.vstack([np.hstack(T[:4]),np.hstack(T[4:]),cv2.resize(cv2.imread('tex/himmel.png'),(1600,800))]); cv2.imwrite('sheet.jpg',s)
