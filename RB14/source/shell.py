"""Reassemble connected mesh islands while preserving per-corner UVs and normals."""
data=np.load(ROOT/'work/body.npz')
P,N,U,F,M,I=[data[k] for k in ('pos','normal','uv','faces','mat','island')]
pages=np.full(len(F),-1,dtype=int)
maps=ROOT/'original/maps'
material('Windscreen','aac9de',.06,.11,coat=.3)
setp('Windscreen',Alpha=.29)
material('Ceramic twill','ffffff',.2,.37,coat=.14)
texture('Ceramic twill',maps/'02.png',normal=maps/'01.png',gain=.27)
original={0:'Ceramic twill',11:'Racing blue',12:'Glass',14:'Glass',13:'Windscreen'}
for mid,key,num,metal,rough in [(1,'Racing blue',4,.035,.52),(2,'Fittings',5,.29,.38),(3,'Instruments',6,.22,.41),(8,'Rain array',12,.25,.24),(9,'Headrest',13,.07,.64),(10,'Tub',14,.09,.54),(28,'Race transfers',25,.02,.51),(29,'Race number',26,.02,.51)]:
    material(key,'ffffff',metal,rough,coat=.016)
    texture(key,(ROOT/'textures'/f'Race{num}.png' if num in [4,25,26] else maps/f'{num:02d}.png'),alpha=mid in [28,29])
    setp(key,Specular_IOR_Level=.165)
    original[mid]=key
material("Mobil 1","ffffff",.03,.52)
texture("Mobil 1",ROOT/"textures/Mobil.png")
material("Puma fin","ffffff",.03,.52)
texture("Puma fin",ROOT/"textures/Fin.png")
if disrupt:
    art=np.load(ROOT/'work/camo.npz')
    pages=art['page'];uvpaint=art['uv']
    for idx,paint_path in enumerate(art['paths']):
        key='Disruptobull  /  %02d'%idx
        material(key,'ffffff',.08 if idx==0 else .02,.54 if idx==0 else .49,coat=.065 if idx==0 else .035)
        texture(key,ROOT/str(paint_path),alpha=idx==1)
        setp(key,Specular_IOR_Level=.26)
# Replaced wishbones, uprights, brakes, wheel sets, switchgear and linkage.
omit={8,9,10,13,16,23,24,25,36,37,39,40,45,46,47,48,60,61,64,65,66,69,83,84,85,88,91,98,100,104,106,112,131,135,172,173,179,180,181,182,185,192,193,194,217,218,219,220,222,225,233,234,244,245,318,324,325,333,335,496,497,498,499,517,518,525,526,528,529,535,536,*range(643,673)}
for island in np.unique(I):
    if island in omit or (disrupt and island==58):continue
    sel=np.flatnonzero(I==island);mid=M[sel[0]]
    if mid not in original:continue
    for page in np.unique(pages[sel]):
        if page==-2:continue
        idx=sel[pages[sel]==page];f=F[idx]
        key=original[mid] if page<0 else 'Disruptobull  /  %02d'%page
        uv=(U[f] if page<0 else uvpaint[idx]).reshape(-1,2).copy();uv[:,1]=1-uv[:,1]
        ids,rev=np.unique(f.flatten(),return_inverse=True);p=P[ids].copy()
        if island==17 and not disrupt:key='Beacon'
        if not disrupt and island in (254,255):
            key='Mobil 1';q=P[f.flatten()]
            uv[:,0]=.5+(q[:,2]+2.531)*(-1 if island==255 else 1)/.56
            uv[:,1]=.5+(q[:,1]-.209-(q[:,2]+2.54)*.051)/.283
            np.clip(uv,.004,.996,out=uv)
        if not disrupt and island in (275,276):
            key='Puma fin';q=P[f.flatten()]
            uv[:,0]=.5+(q[:,2]+.714)*(-1 if island==276 else 1)/.097
            uv[:,1]=(q[:,1]-.123)/.431
            np.clip(uv,.004,.996,out=uv)
        if disrupt and island in (249,250):
            t=np.clip((.764-p[:,1])/.122,0,1)
            p[:,0]-=np.sign(p[:,0])*.044*t;p[:,1]+=.045*t
        owner='RearFlap' if island in [132,262,849] else 'Chassis'
        if owner=='RearFlap':p[:,1]+=.0028
        section('03  •  '+('Markings' if mid>=28 else 'Aero surfaces' if mid in [0,1] else 'Equipment'))
        name={12:'Mirror L',14:'Mirror R',11:'Halo • titanium',13:'Aeroscreen'}.get(mid,f'{key}  |  {island:03d}')
        with attach(owner):
            o=mesh(name,key,p.tolist(),rev.reshape(-1,3).tolist())
            o['source_index']=int(island)
            layer=o.data.uv_layers.new(name='UVMap')
            layer.uv.foreach_set('vector',np.ascontiguousarray(uv,dtype='f').flatten())
            o.data.normals_split_custom_set_from_vertices([convert(n) for n in N[ids].tolist()])
