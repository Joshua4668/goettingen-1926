import re,glob,json,pickle,numpy as np
from lxml import etree
from pyproj import Transformer
E0,N0=564800.,5709500.
B='{http://www.opengis.net/citygml/building/1.0}';G='{http://www.opengis.net/gml}'
def ln(t): return etree.QName(t).localname if isinstance(t.tag,str) else ''
out=[]
def polys(el):
    r=[]
    for p in el.iter(G+'Polygon'):
        rings=[]
        for q in p.iter(G+'posList'):
            a=np.array(q.text.split(),float).reshape(-1,3); a[:,0]-=E0;a[:,1]-=N0
            if np.allclose(a[0],a[-1]): a=a[:-1]
            rings.append(a)
        if rings and len(rings[0])>2: r.append(rings)
    return r
for f in sorted(glob.glob('LoD2*.gml')):
    for _,b in etree.iterparse(f,tag='{*}Building',huge_tree=True):
        for t in [b]+[c for c in b.iter() if ln(c)=='BuildingPart']:
            d=dict(wall=[],roof=[],ground=[]); 
            for c in t:
                n=ln(c)
                if n=='boundedBy':
                    s=c[0]; k={'WallSurface':'wall','RoofSurface':'roof','GroundSurface':'ground'}.get(ln(s))
                    if k: d[k]+=polys(s)
                elif n in('function','measuredHeight','roofType'): d[n]=c.text
            if not d['roof']: continue
            d['id']=next((v for k,v in b.attrib.items() if k.endswith('id')),''); d['part']=next((v for k,v in t.attrib.items() if k.endswith('id')),''); d['fn']=d.get('function') or next((c.text for c in b if ln(c)=='function'),'')
            P=np.concatenate([r[0] for r in d['roof']]); d['c']=P[:,:2].mean(0)
            if abs(d['c'][0])<900 and abs(d['c'][1])<900: out.append(d)
        b.clear()
print(len(out)); pickle.dump(out,open('haeuser.pkl','wb'))
T=Transformer.from_crs(4326,25832,always_xy=True); o=json.load(open('osm.json')); W=[]
for e in o['elements']:
    if 'geometry' in e: g=np.array([(p['lon'],p['lat']) for p in e['geometry']]); 
    elif 'lon' in e: g=np.array([(e['lon'],e['lat'])])
    else: continue
    x,y=T.transform(g[:,0],g[:,1]); W.append((e.get('tags',{}),np.stack([x-E0,y-N0],1),e['id']))
pickle.dump(W,open('osm.pkl','wb'))
