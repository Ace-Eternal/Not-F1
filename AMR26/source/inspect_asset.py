"""Codex 2026-12-26 · 原始材质、UV 和连通域索引。"""
import json,struct,io
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from PIL import Image, ImageDraw

def load(path):
    with open(path,'rb') as f:
        f.seek(12)
        n,t=struct.unpack('<II',f.read(8))
        j=json.loads(f.read(n))
        f.read(8)
        b=f.read()
    def view(i):
        v=j['bufferViews'][i]
        a=v.get('byteOffset',0)
        return b[a:a+v['byteLength']]
    def get(i):
        a=j['accessors'][i]
        dtype={5126:'f',5123:'H',5125:'I',5121:'B'}
        if 'bufferView' in a:
            arr=np.frombuffer(view(a['bufferView']),dtype[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
        else:
            arr=np.zeros((a['count'],{'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]),dtype=dtype[a['componentType']])
        if 'sparse' in a:
            sp=a['sparse']
            ind,val=sp['indices'],sp['values']
            ids=np.frombuffer(view(ind['bufferView']),dtype[ind['componentType']],count=sp['count'],offset=ind.get('byteOffset',0))
            arr=arr.copy()
            arr[ids]=np.frombuffer(view(val['bufferView']),dtype[a['componentType']],count=len(ids)*arr.shape[1],offset=val.get('byteOffset',0)).reshape(len(ids),-1)
        return arr
    return j,view,get

def components(v,t):
    _,rev=np.unique(np.round(v,5),axis=0,return_inverse=True)
    a=rev.reshape(-1)[t]
    g=coo_matrix((np.ones(a.size),(a.ravel(),np.roll(a,1,axis=1).ravel())),shape=(len(v),)*2)
    return connected_components(g,directed=False)[1][a[:,0]]

if __name__=='__main__':
    j,view,get=load('work/base.glb')
    sheet=Image.new('RGB',(1080,180*5),'#505050')
    draw=ImageDraw.Draw(sheet)
    out=open('checks/islands.txt','w')
    for i,p in enumerate(j['meshes'][0]['primitives']):
        mat=j['materials'][p['material']]
        a=p['attributes']
        v=get(a['POSITION']);t=get(p['indices']).reshape(-1,3)
        uv=get(a['TEXCOORD_0'])
        c=components(v,t)
        np.savez('work/%02d.npz'%i,v=v,t=t,uv=uv,n=get(a['NORMAL']),c=c)
        print(i,mat['name'],mat.get('alphaMode'),len(np.unique(c)),list(a),mat.get('pbrMetallicRoughness'))
        for k in np.unique(c):
            x=v[t[c==k].ravel()]
            print('%02d.%04d %6d'%(i,k,len(x)//3),*np.rint(np.r_[x.min(0),x.max(0)]*1000).astype(int),file=out)
        idx=mat.get('pbrMetallicRoughness',{}).get('baseColorTexture',{}).get('index')
        if idx is None: continue
        im=Image.open(io.BytesIO(view(j['images'][j['textures'][idx]['source']]['bufferView'])))
        xy=i%6*180,i//6*180
        draw.text(xy,str(i)+' '+str(im.size))
        im.thumbnail((160,160));im=im.convert('RGBA')
        sheet.paste(im,(xy[0],xy[1]+18),im)
    sheet.save('checks/maps.png')
