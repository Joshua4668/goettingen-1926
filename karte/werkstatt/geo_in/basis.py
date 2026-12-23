from scipy.ndimage import map_coordinates
import pickle,glob,re,numpy as np,tifffile,cv2
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import STRtree
E0,N0=564800,5709500
ALT=Polygon([(-215,415),(-320,330),(-400,180),(-440,60),(-450,-40),(-425,-130),(-340,-235),(-215,-320),(-60,-368),(110,-368),(320,-375),(400,-290),(440,-150),(500,-20),(520,60),(480,190),(440,300),(400,440),(300,560),(180,580),(60,520),(-30,540),(-130,480)])
def dgm():
    A=np.zeros((3000,2000),np.float32)  # N von 5711000 abwärts, E ab 564000
    for f in glob.glob('dgm1*.tif'):
        e,n=map(int,re.findall(r'32_(\d+)_(\d+)_1',f)[0]); a=tifffile.imread(f); A[(5710-n)*1000:(5711-n)*1000,(e-564)*1000:(e-563)*1000]=a
    return A
A=dgm(); As=cv2.GaussianBlur(A,(0,0),2.0)
def hoehe(x,y):
    x=np.asarray(x,np.float32);y=np.asarray(y,np.float32); sh=x.shape
    c=(x+E0-564000-.5).reshape(-1,1).astype(np.float32); r=(5711000-(y+N0)-.5).reshape(-1,1).astype(np.float32)
    return map_coordinates(As,[r.ravel(),c.ravel()],order=1,mode='nearest').reshape(sh)
H=pickle.load(open('haeuser.pkl','rb')); W=pickle.load(open('osm.pkl','rb'))
