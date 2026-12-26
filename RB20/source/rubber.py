def paintSurfaces(env):
    globals().update({k:v for k,v in env.items() if not k.startswith('__')})
    import importlib.util,types
    path=Path(__file__).resolve().parents[2]/'W11/source/racing_rubber.py'
    spec=importlib.util.spec_from_file_location('racing_rubber',path)
    art=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(art)
    art.make(types.SimpleNamespace(**env,compoundStencil=compoundStencil),True)
    maps()
def normal(height,gain):
    x=(np.roll(height,1,1)-np.roll(height,-1,1))*gain
    y=(np.roll(height,-1,0)-np.roll(height,1,0))*gain
    n=np.sqrt(1+x*x+y*y)
    return raster(np.stack([127.5*(1+x/n),127.5*(1+y/n),127.5*(1+1/n)],axis=-1))
def compoundStencil(arc):
    """Transfer at both ends of the medium compound stripe. The small
    field at the start of the arc approximates the tree and check mark."""
    film=Image.new('L',(2048,2048))
    d=ImageDraw.Draw(film)
    for c in (0,180):d.arc((54,54,1994,1994),c-40,c+40,fill=255,width=69)
    ink=np.array(film)
    mark=Image.new('RGBA',(89,90))
    d=ImageDraw.Draw(mark)
    d.line([(5,39),(12,33),(21,37),(29,57),(31,57),(39,25),(48,11),(55,7),(63,8),(68,15),
            (69,25),(76,30),(77,37),(74,40),(81,44),(81,49),(77,55),(63,55),
            (62,61),(49,61),(49,41)],width=6,fill='white',joint='curve')
    mark.alpha_composite(letters('FSC',57,19,'white','Arial Bold',4),(19,69))
    for c in (.804,.804+math.pi):arc(ink,mark,c,932)
    arc(ink,pirelli(842,129,'white'),0,858)
    arc(ink,letters('P ZERO',1062,115,'white','Arial Black',52,.33),math.pi,857)
    return ink
def maps():
    n=512
    v,u=np.indices((n,n),dtype=np.float32)
    # A 121.6 mm repeat spans 32 tows in each direction at 3.8 mm pitch.
    color,relief,gloss=laminate.weave((u+.5)*.2375,(v+.5)*.2375)
    save(raster(np.stack((color,color+.65,color+1.33),axis=-1)),'Carbon')
    save(normal(relief,.335),'Carbon_N')
    save(raster(gloss+5).convert('RGB'),'Carbon_R')
