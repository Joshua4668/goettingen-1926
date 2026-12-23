import json,re,numpy as np,cv2,math
from PIL import Image,ImageDraw,ImageFont
g=json.load(open('/home/claude/recherche/grafiken.json')); S=4096; A=Image.new('RGB',(S,S),(120,110,95)); D=ImageDraw.Draw(A); IX={}
F=lambda k,s:ImageFont.truetype(f'/home/claude/fonts/{k}.ttf',s)
C=lambda c:tuple(int(v) for v in c)
def text(t,k,cx,cy,w,h,fill,dr=D,kontur=None):
    s=int(h*1.3)
    while s>8:
        f=F(k,s); b=dr.textbbox((0,0),t,font=f)
        if b[2]-b[0]<=w and b[3]-b[1]<=h: break
        s-=2
    p=(cx-(b[0]+b[2])/2,cy-(b[1]+b[3])/2)
    if kontur: dr.text((p[0]+3,p[1]+3),t,font=f,fill=kontur)
    dr.text(p,t,font=f,fill=fill)
def ablage(n,x,y,w,h,**k): IX[n]=dict(u=[x/S,y/S,(x+w)/S,(y+h)/S],a=w/h,**k)
# 1) Ladenschilder 1024x160
for i,l in enumerate(g['ladenschilder'][:48]):
    x,y=(i%4)*1024,(i//4)*160; bg,fg=C(l['hintergrund']),C(l['schrift']); _l=lambda q:.3*q[0]+.59*q[1]+.11*q[2]; fg=fg if abs(_l(bg)-_l(fg))>105 else tuple(int(v*.5) for v in fg) if _l(bg)>128 else (246,226,170); D.rectangle([x,y,x+1023,y+159],fill=bg)
    if l['art']!='wandschrift':
        if l['art']=='glas': D.rectangle([x+10,y+10,x+1013,y+149],outline=fg,width=3); D.rectangle([x+18,y+18,x+1005,y+141],outline=fg,width=1)
        elif l['art']=='holz': D.rectangle([x+7,y+7,x+1016,y+152],outline=tuple(int(v*.6) for v in bg),width=9)
        else: D.rectangle([x+12,y+12,x+1011,y+147],outline=fg,width=5)
    k=l['schriftart']; z=l.get('zeile2'); dk=tuple(int(v*.45) for v in bg)
    if z: text(l['text'],k,x+512,y+62,930,78,fg,kontur=dk); text(z,k if k!='fraktur' else 'antiqua',x+512,y+122,820,30,fg)
    else: text(l['text'],k,x+512,y+80,900,104,fg,kontur=dk)
    ablage(f'laden{i}',x,y,1024,160,art=l['art'],text=l['text'])
# 2) Emaille 256x340
y0=1920; P=dict(dunkelbraun=(70,42,28),creme=(240,228,196),orange=(222,120,44),kobaltblau=(28,62,140),weiß=(244,242,234),goldgelb=(236,184,60),dunkelrot=(132,28,30),gelb=(240,200,60),braun=(110,70,40),dunkelgrün=(26,70,50),gold=(214,172,76),hellblau=(150,192,216),dunkelblau=(24,40,84),schwarz=(24,24,26),rot=(190,40,34),ocker=(204,150,70),nachtblau=(20,28,62),rotbraun=(134,62,40),türkis=(60,150,150),königsblau=(34,66,156),hellgrün=(150,186,104),altrosa=(206,150,146),zinnober=(214,72,42),violett=(96,60,120))
def motiv(t,cx,cy,r,a,b,c):
    e=lambda x0,y0_,x1,y1,f:D.ellipse([cx+x0*r,cy+y0_*r,cx+x1*r,cy+y1*r],fill=f); p=lambda pts,f:D.polygon([(cx+x*r,cy+y*r) for x,y in pts],fill=f); q=lambda x0,y0_,x1,y1,f:D.rectangle([cx+x0*r,cy+y0_*r,cx+x1*r,cy+y1*r],fill=f); t=t.lower()
    if 'kaffee' in t and 'malz' not in t and 'haus' not in t: p([(-.6,-.1),(.5,-.1),(.35,.6),(-.45,.6)],b); D.arc([cx+.3*r,cy,cx+.85*r,cy+.45*r],-90,100,fill=b,width=9); e(-.85,.55,.75,.75,b); [D.arc([cx+(k*.3-.15)*r,cy-.75*r,cx+(k*.3+.1)*r,cy-.2*r],90,270,fill=b,width=6) for k in(-1,0,1)]
    elif 'malz' in t: [ (D.line([(cx+k*.2*r,cy+.8*r),(cx+k*.45*r,cy-.4*r)],fill=c,width=6),[e(k*.45*(1-j*.12)-.09,-.75+j*.2,k*.45*(1-j*.12)+.09,-.5+j*.2,c) for j in range(4)]) for k in(-1,0,1)]
    elif 'kakao' in t: p([((1 if k%2 else .45)*math.cos(k*math.pi/8)*.85,(1 if k%2 else .45)*math.sin(k*math.pi/8)*.85) for k in range(16)],b); e(-.22,-.45,.22,.45,c)
    elif 'schokol' in t: [e(math.cos(k)*.5-.25,math.sin(k)*.5-.25,math.cos(k)*.5+.25,math.sin(k)*.5+.25,b) for k in np.arange(6)*1.047]; e(-.25,-.25,.25,.25,c)
    elif 'seife' in t: D.line([(cx-r,cy-.5*r),(cx+r,cy-.45*r)],fill=c,width=4); p([(-.8,-.48),(-.25,-.47),(-.25,.35),(-.8,.35)],b); p([(-.1,-.47),(.75,-.46),(.6,-.15),(.5,-.15),(.5,.4),(.1,.4),(.1,-.15),(-.0,-.15)],b)
    elif 'wasch' in t: p([(-.1,-.9),(.45,-.9),(.12,-.2),(.5,-.2),(-.3,.9),(-.05,.1),(-.45,.1)],c)
    elif 'schuh' in t: p([(-.35,-.8),(.15,-.8),(.15,.15),(.8,.4),(.8,.7),(-.35,.7)],b if b!=a else c); q(-.35,.68,.8,.8,c)
    elif 'zigar' in t: e(-.7,-.8,.7,.6,c); p([(-.1,-.6),(-.1,.3),(.55,.3)],b); p([(-.8,.4),(.8,.4),(.5,.7),(-.5,.7)],b)
    elif 'tabak' in t: e(-.75,-.75,.75,.75,b); q(-.1,-.1,.75,.05,c); p([(-.5,-.3),(-.05,-.3),(-.1,.35),(-.45,.35)],c)
    elif 'pils' in t: p([(-.35,-.6),(.35,-.6),(.27,.75),(-.27,.75)],c); e(-.42,-.85,.42,-.4,a if a!=b else (255,255,255)); D.arc([cx+.2*r,cy-.35*r,cx+.65*r,cy+.35*r],-90,90,fill=c,width=9)
    elif 'sprudel' in t: q(-.22,-.2,.22,.8,b); q(-.1,-.85,.1,-.2,b); q(-.22,.1,.22,.45,c)
    elif 'näh' in t: D.line([(cx-.5*r,cy+.8*r),(cx+.5*r,cy-.8*r)],fill=b,width=10); D.arc([cx-.8*r,cy-.6*r,cx+.6*r,cy+.6*r],20,300,fill=c,width=5)
    elif 'fahrräder' in t: p([(-.95,.0),(-.4,-.25),(.4,-.2),(.75,-.5),(.98,-.38),(.7,-.15),(.9,.45),(.55,.05),(.05,.05),(-.35,.1),(-.8,.5),(-.6,.02)],b)
    elif 'reifen' in t: e(-.8,-.8,.8,.8,c); e(-.6,-.6,.6,.6,a); e(-.12,-.12,.12,.12,b)
    elif 'suppe' in t: p([(-.7,-.1),(.7,-.1),(.55,.65),(-.55,.65)],b); q(-.8,-.2,.8,-.08,c); q(-.12,-.38,.12,-.2,c)
    elif 'tinte' in t: p([(-.5,.0),(.3,.0),(.45,.75),(-.65,.75)],b); q(-.25,-.2,.05,.0,b); p([(.0,-.1),(.6,-.95),(.85,-.8),(.1,-.05)],b)
    elif 'glüh' in t: e(-.45,-.7,.45,.25,b); q(-.18,.2,.18,.6,c); [D.line([(cx+math.cos(k)*.6*r,cy-.22*r+math.sin(k)*.6*r),(cx+math.cos(k)*.92*r,cy-.22*r+math.sin(k)*.92*r)],fill=b,width=6) for k in np.arange(8)*.785]
    elif 'margar' in t: p([(-.7,-.35),(-.4,-.65),(.4,-.65),(.7,-.35),(.6,.6),(-.6,.6)],b); p([(-.5,-.3),(.5,-.3),(.42,.45),(-.42,.45)],c)
    elif 'konzert' in t: e(-.2,-.85,.15,-.5,b); p([(-.35,-.45),(.3,-.45),(.45,.85),(-.45,.85)],b); D.line([(cx-.8*r,cy-.5*r),(cx+.55*r,cy-.1*r)],fill=c,width=7)
    elif 'tanz' in t: e(-.45,-.8,-.15,-.5,b); e(.05,-.75,.35,-.45,c); p([(-.6,-.45),(0,-.45),(-.1,.85),(-.5,.85)],b); p([(.0,-.4),(.4,-.4),(.8,.85),(.0,.85)],c)
    elif 'licht' in t: p([(-.9,-.6),(.9,-.95),(.9,.6)],b); q(-1,-.75,-.75,-.4,c)
    else: q(-.7,-.6,.7,.7,b); [q(-.55,-.35+.22*k,.55,-.27+.22*k,a if k else c) for k in range(5)]
for i,l in enumerate(g['emaille'][:32]):
    x,y=(i%16)*256,y0+(i//16)*340; f=[P.get(c,(200,60,50)) for c in l['farben']]; a,b,c=(f+f)[:3]; D.rectangle([x,y,x+255,y+339],fill=a); D.rectangle([x+7,y+7,x+248,y+332],outline=b,width=5)
    n=re.sub(r'^Plakat: ','',l['text']); w=re.split(r' - |, ',n)[0].split(' '); k=['jugendstil','grotesk','fraktur','jugendstil','grotesk'][i%5]; o=' '.join(w[:-1]) if len(w)>1 else w[0]; u=w[-1] if len(w)>1 else ''
    L_=lambda q:.3*q[0]+.59*q[1]+.11*q[2]; b2=b if abs(L_(a)-L_(b))>70 else ((250,240,215) if L_(a)<128 else (40,30,26)); c2=c if abs(L_(a)-L_(c))>75 else b2; motiv(l['text'],x+128,y+172,84,a,b2,c); text(u or 'täglich',k,x+128,y+294,215,48,c2); text(o,k,x+128,y+42,215,40,b2); ablage(f'emaille{i}',x,y,256,340,plakat=l['text'].startswith('Plakat'))
# 3) Gedenktafeln 512x200
y0=2600
for i,l in enumerate(g['gedenktafeln'][:24]):
    x,y=(i%8)*512,y0+(i//8)*200; D.rectangle([x,y,x+511,y+199],fill=(232,228,218)); D.rectangle([x+8,y+8,x+503,y+191],outline=(196,188,174),width=3); w=l['person'].split(' '); nn=l['person']
    if len(nn)>19: h=len(w)//2+len(w)%2; text(' '.join(w[:h]),'antiqua',x+256,y+66,440,44,(44,40,38)); text(' '.join(w[h:]),'antiqua',x+256,y+130,440,44,(44,40,38))
    else: text(nn,'antiqua',x+256,y+100,440,62,(44,40,38))
    ablage(f'tafel{i}',x,y,512,200,person=l['person'],adresse=l['adresse'])
# 4) Inschriften 2048x84, hell auf Holz
y0=3200; I=[re.sub(r'\[.*?\]','…',l['text']) for l in g['inschriften']][:18]
for i,t in enumerate(I):
    x,y=(i%2)*2048,y0+(i//2)*84; D.rectangle([x,y,x+2047,y+83],fill=(74,50,36)); D.rectangle([x,y+3,x+2047,y+7],fill=(150,110,60)); D.rectangle([x,y+76,x+2047,y+80],fill=(150,110,60)); text(t.replace('§','S'),'fraktur',x+1024,y+42,1960,54,(232,200,120)); ablage(f'inschrift{i}',x,y,2048,84,text=t,ort=g['inschriften'][i]['ort'])
# 5) Amtliches 340x170, Wappen, Verbot
y0=3956-0
for i,l in enumerate(g['amtliches'][3:15]):
    x,y=i*300,y0; D.rectangle([x,y,x+299,y+139],fill=C(l['farben']['grund'])); fg=C(l['farben']['schrift']); D.rectangle([x+5,y+5,x+294,y+134],outline=fg,width=3); w=l['text'].split(' - ')[0].split(' '); h=(len(w)+1)//2; z=[' '.join(w[:h]),' '.join(w[h:])]; z=[q for q in z if q]; [text(q,'antiqua',x+150,y+(70 if len(z)==1 else 45+50*j),260,40,fg) for j,q in enumerate(z)]; ablage(f'amt{i}',x,y,300,140)
# Stadtwappen 256x256 bei x=3700
x,y=3712,3712; W=[(x+20,y+12),(x+236,y+12),(x+236,y+140),(x+128,y+246),(x+20,y+140)]; D.rectangle([x,y,x+255,y+255],fill=(214,196,164)); D.polygon(W,fill=(178,34,34)); D.polygon([(x+20,y+12),(x+236,y+12),(x+236,y+112),(x+20,y+112)],fill=(30,74,140))
for k in(-1,0,1): cx=x+128+k*62; D.rectangle([cx-20,y+52,cx+20,y+108],fill=(232,232,228)); D.polygon([(cx-26,y+52),(cx+26,y+52),(cx,y+20)],fill=(190,44,38)); D.rectangle([cx-6,y+66,cx+6,y+84],fill=(40,40,50))
D.rectangle([x+20,y+104,x+236,y+114],fill=(232,232,228)); go=(222,176,58); D.ellipse([x+84,y+136,x+170,y+170],fill=go); D.ellipse([x+66,y+122,x+104,y+160],fill=go); [D.line([(x+q,y+160),(x+q-6,y+196)],fill=go,width=9) for q in(94,112,146,162)]; D.arc([x+150,y+118,x+190,y+160],90,300,fill=go,width=7); D.line(W+[W[0]],fill=(60,44,30),width=6); ablage('wappen',x,y,256,256)
a=np.array(A); a=cv2.addWeighted(cv2.xphoto.oilPainting(a,2,1),.7,a,.3,0); st=cv2.resize(cv2.imread('tex/neutral.png'),(S,S)).mean(2,keepdims=True)/255; a=np.clip(a*(.80+.26*st),0,255).astype(np.uint8); cv2.imwrite('tex/schilder2.png',a[...,::-1])
# Straßenschilder
s=json.load(open('stadt_out/stadt.json'))['strassen']; UM={'Goetheallee':'Allee','Goethe-Allee':'Allee'}; B=Image.new('RGB',(2048,2048),(28,62,120)); DB=ImageDraw.Draw(B); IS={}
for i,n in enumerate(sorted(s)[:80]):
    x,y=(i%4)*512,(i//4)*100; DB.rectangle([x+5,y+5,x+506,y+94],outline=(240,240,232),width=3); text('Allee' if n.startswith('Allee') else n,'fraktur',x+256,y+50,460,56,(244,244,240),dr=DB); IS['Goethe-Allee' if n.startswith('Allee') else n]=[x/2048,y/2048,(x+512)/2048,(y+100)/2048]
DB.rectangle([0,1840,2047,1901],fill=(196,188,172)); text('GVILIELMVS · IV · REX · ACADEMIAE · SVAE · GEORGIAE · AVGVSTAE · ET · BONIS · ARTIBVS · MDCCCXXXVII','antiqua',1024,1871,1990,40,(66,58,62),dr=DB); IS['_aula']=[0,1840/2048,1,1902/2048]  # GUILIELMUS
B.save('tex/strschild.png'); json.dump(dict(tafeln=IX,strassen=IS),open('schilder.json','w'),ensure_ascii=False); print(len(IX),len(IS),[n for n in s if 'llee' in n])
v=[cv2.resize(cv2.imread(f'tex/{k}.png'),(480,480)) for k in('asphalt','reihen','bogen','kies')]; o=cv2.resize(cv2.imread('tex/schilder2.png'),(1920,1920)); cv2.imwrite('sheet3.jpg',np.vstack([np.hstack(v),o]))
