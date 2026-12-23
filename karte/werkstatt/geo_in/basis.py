from scipy.ndimage import map_coordinates
import pickle,glob,re,numpy as np,tifffile,cv2
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import STRtree
import stadtwall
E0,N0=564800,5709500
def dgm():
    A=np.zeros((3000,2000),np.float32)  # N von 5711000 abwärts, E ab 564000
    for f in glob.glob('dgm1*.tif'):
        e,n=map(int,re.findall(r'32_(\d+)_(\d+)_1',f)[0]); a=tifffile.imread(f); A[(5710-n)*1000:(5711-n)*1000,(e-564)*1000:(e-563)*1000]=a
    return A
H=pickle.load(open('haeuser.pkl','rb')); W=pickle.load(open('osm.pkl','rb'))
A=dgm(); WALL,ALT=stadtwall.lesen(W,A)   # ALT: Altstadt innerhalb der Wallkrone
As=stadtwall.gelaende(A,cv2.GaussianBlur(A,(0,0),2.0),WALL,W)
MAUERN=stadtwall.mauern(A,WALL,W); TREPPEN=stadtwall.treppen(As,WALL,W,ALT); GRENZE=stadtwall.grenze(As,WALL,ALT); As=stadtwall.einebnen(stadtwall.einschneiden(As,MAUERN,TREPPEN))
def hoehe(x,y):
    x=np.asarray(x,np.float32);y=np.asarray(y,np.float32); sh=x.shape
    c=(x+E0-564000-.5).reshape(-1,1).astype(np.float32); r=(5711000-(y+N0)-.5).reshape(-1,1).astype(np.float32)
    return map_coordinates(As,[r.ravel(),c.ravel()],order=1,mode='nearest').reshape(sh)
