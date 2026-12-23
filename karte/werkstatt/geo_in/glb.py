import numpy as np,json,struct
def schreibe(path,meshes):
    """meshes: Liste (node, material|None, P(n,3) Z-up, N, UV|None, C|None, I)"""
    B=bytearray(); V=[];A=[];M=[];Nd=[];mats=[]
    def acc(a,ct,ty,tgt,norm=False,mm=False,pad=False):
        if pad: a=np.c_[a,np.zeros(len(a),a.dtype)]
        while len(B)%4: B.append(0)
        V.append(dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes,target=tgt,**({'byteStride':8} if pad else {}))); B.extend(a.tobytes()); d=dict(bufferView=len(V)-1,componentType=ct,count=len(a),type=ty)
        if norm: d['normalized']=True
        if mm: d['min']=a.min(0).tolist(); d['max']=a.max(0).tolist()
        A.append(d); return len(A)-1
    z=lambda p:np.stack([p[:,0],p[:,2],-p[:,1]],1).astype(np.float32)
    for name,mat,P,N,U,C,I in meshes:
        at=dict(POSITION=acc(z(P),5126,'VEC3',34962,mm=True)); 
        if N is not None: at['NORMAL']=acc(np.round(np.clip(z(N),-1,1)*32767).astype(np.int16),5122,'VEC3',34962,norm=True,pad=True)
        if U is not None: at['TEXCOORD_0']=acc(U.astype(np.float32),5126,'VEC2',34962)
        if C is not None: at['COLOR_0']=acc((np.clip(np.c_[C,np.ones(len(C))] if C.shape[1]==3 else C,0,1)*65535).astype(np.uint16),5123,'VEC4',34962,norm=True)
        pr=dict(attributes=at,indices=acc(I.astype(np.uint32),5125,'SCALAR',34963))
        if mat:
            if mat not in mats: mats.append(mat)
            pr['material']=mats.index(mat)
        M.append(dict(name=name,primitives=[pr])); Nd.append(dict(name=name,mesh=len(M)-1))
    while len(B)%4: B.append(0)
    j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(Nd))))],nodes=Nd,meshes=M,accessors=A,bufferViews=V,buffers=[dict(byteLength=len(B))])
    if mats: j['materials']=[dict(name=m,pbrMetallicRoughness=dict(metallicFactor=0)) for m in mats]
    s=json.dumps(j).encode(); s+=b' '*(-len(s)%4)
    open(path,'wb').write(struct.pack('<III',0x46546C67,2,12+8+len(s)+8+len(B))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(B),0x004E4942)+bytes(B))
