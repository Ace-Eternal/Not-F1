def paintSurfaces(env):
    globals().update({k:v for k,v in env.items() if not k.startswith('__')})
    import importlib.util,types
    path=Path(__file__).resolve().parents[2]/'W11/source/racing_rubber.py'
    spec=importlib.util.spec_from_file_location('racing_rubber',path)
    art=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(art)
    def wear(image,name):
        width,height=image.size
        y,x=np.indices((height,width),dtype='f')
        q=np.abs((y+.5)*2/height-1)
        phase=np.abs(((x+.5)*52/width+.5)%1-.5)
        grooved=1-ease((np.minimum.reduce([abs(q-c) for c in (.069,.345,.652)])-.010)/.012)
        joints=(1-ease((phase-.022)/.036))*ease((q-.065)/.022)*(1-ease((q-.92)/.08))
        channel=np.maximum(grooved,joints)
        a=np.asarray(image,dtype='f')
        if name=='Slick':
            a=a*(.976-.685*channel)[:,:,None]
            a+=np.array([2.,0.,-1.])[None,None,:]
        elif name=='Slick_R':
            a=a+channel[:,:,None]*49+9
        else:
            relief=normal(-.48*channel,.76)
            a+=np.asarray(relief,dtype='f')-np.array([128.,128.,255.])
        save(raster(a),name)
    model=types.SimpleNamespace(**env)
    model.save=wear
    art.contact_band(model,False)
    maps()
def normal(height,gain):
    x=(np.roll(height,1,1)-np.roll(height,-1,1))*gain
    y=(np.roll(height,-1,0)-np.roll(height,1,0))*gain
    n=np.sqrt(1+x*x+y*y)
    return raster(np.stack([127.5*(1+x/n),127.5*(1+y/n),127.5*(1+1/n)],axis=-1))
def maps():
    n=512
    v,u=np.indices((n,n),dtype=np.float32)
    a=(u+v)/32;b=(v-u)/32
    over=((np.floor(a)+np.floor(b)).astype(int)%4<2)
    warp=np.where(over,a,b)
    weft=np.where(over,b,a)
    thread=np.sin(warp*PI*22)+.4*np.cos(warp*PI*14)
    sheen=np.sin((warp%1)*PI)**.5
    warpHeight=sheen*(.95+.17*np.cos(weft*PI+.4))+.035*thread
    color=13+sheen*np.where(over,17,7)+thread*2+np.sin(weft*PI)*1.7
    save(raster(np.stack((color,color+3,color+9),axis=-1)),'Carbon')
    save(normal(warpHeight,.32),'Carbon_N')
    save(raster(85-16*sheen+thread*4+np.where(over,0,9)).convert('RGB'),'Carbon_R')
