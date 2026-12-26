"""Component-level integration of the original Dave Love R26, CC BY 4.0.
See assets/CREDITS.md. Blender convention X right, Y forward, Z up.
"""
import numpy as np
cache=ROOT/'work'/'parts'
credit=(SRC/'assets'/'CREDITS.md').read_text()
bpy.data.texts.new('02   •   Attribution.md').write(credit)
groups['R26']['Creator']='2026 Audi R26 by Dave Love SketchFab | CC BY 4.0'
groups['R26']['Source']='https://sketchfab.com/3d-models/2026-audi-r26-32bf228264b047669b100b0f1b8769ac'
groups['R26']['Edition']='Nico Hülkenberg 27' if RACE else 'Berlin show car | R26'
groups['R26']['Adaptation']='1996uno / parts, finish, mechanical detail, rig & studio'
if RACE:scene.name='Audi Revolut F1 Team   /   27   ·   Hülkenberg'
bpy.context.view_layer.update()
# Maps are kept in the source UV layout. The small paint palette is
# assigned to separate clearcoat, titanium and composite shaders below.
sourceMats={int(k):v for k,v in json.loads((cache/'materials.json').read_text()).items()}
for i,key in sourceMats.items():
    metal,rough,coat={0:(.33,.23,.33),4:(.34,.38,.27),6:(.28,.34,.33),7:(.68,.32,.34),8:(.37,.37,.2),9:(.27,.416,.24),10:(.7,.263,.39),14:(.12,.342,.13),15:(.86,.274,.24),24:(.24,.456,.12),29:(.02,.65,.0)}.get(i,(.15,.371,.19))
    material(key,'ffffff',metal,rough,key,coat,key if (TEX/(key+'_N.png')).exists() else None,.45)
    m=mats[key];nodes=m.node_tree.nodes;links=m.node_tree.links
    shader=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    if i in {5,14,28}:
        tex=shader.inputs['Base Color'].links[0].from_node
        links.new(tex.outputs['Alpha'],shader.inputs['Alpha'])
        m.surface_render_method='DITHERED'
    if i==29:shader.inputs['Sheen Weight'].default_value=.15
material('Monza','242529',.37,.298,coat=.3)
material('Rim black','1f2126',.58,.269,coat=.4)
material('Windscreen','acbec8',.18,.06,coat=.23)
glassmat=mats['Windscreen']
next(n for n in glassmat.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Transmission Weight'].default_value=.83
def dlmat(i):
    return {1:'Glass',2:'Glass',3:'Windscreen',11:'Brake',15:'Steel',16:'Black gloss'}.get(i,sourceMats.get(i))
# Wheel and flap pivots are housed in a separate controls collection.
section('00  •  Moving assemblies')
for s in sides:
    for front in (True,False):
        suf=('F' if front else 'R')+side(s)
        center=(s*(FX if front else RX),RAD,FZ if front else RZ)
        group('King'+suf,center,'R26');group('Spin'+suf,center,'King'+suf)
    group('Front flap '+side(s),(s*.349,.219,-2.568),'Chassis')
group('Rear flap',(0,.866,2.071),'Chassis')
group('Steering',(0,.645 if RACE else .605,-.635),'Chassis')
def tagpart(i,j,lo,hi):
    # Bounds in raw asset frame, positive longitudinal towards nose.
    x0,y0,h0=lo;x1,y1,h1=hi;X=max(x1,-x0);Y=(y1+y0)*.5
    s=1 if x1>-x0 else -1
    suf=('F' if Y>0 else 'R')+side(s)
    out='Chassis'
    label=sourceMats.get(i,'').replace('DL_','').split('_')[0]
    if i in (12,13,17,18,19):return None
    if not RACE:
        if i in (8,9) and y0>1.43 and X<.236:return None
        if i==8 and h1>.6 and y0>0:return None
        if i==6 and 1.72<y0<1.74 and X<.285:return None
        if i==7 and 1.72<y0<1.74 and X<.285:return None
        if i==4 and X<.235 and y0>1.25:return None
        if X<.208 and 1.35<Y<1.98 and h0>.344 and i!=14:return None
        if i==14 and y0>1.68:return None
    if i in (10,11):
        return '11   /   Wheels   ·   '+suf,('Magnesium rim' if i==10 else 'Disc bell'),'Spin'+suf
    if i in (17,18,19,20,21,22,23,24,25,26,27,28) or (i==4 and j==0) or (i==14 and j==7) or (i==5 and j==0):
        return '14   /   Steering wheel   ·   multifunction',('Wheel body' if i==4 else label),'Steering'
    if i in (15,29,16):
        return '15   /   Cockpit   ·   restraint',('Webbing' if i==29 else 'Buckle'),'Chassis'
    if i in (1,2) or (i==3 and j!=0) or (i==0 and Y>0) or (i in (7,14,8) and .07<y0<.66 and .4<y1<.695 and X>.345 and h1>.687):
        return '16   /   Mirrors and outriggers',('Mirror' if i in (1,2) else 'Stalk & pod')+' '+side(s),out
    if (i==7 and j in (501,503)) or (i==14 and h0>.788 and y0>0 and y1<.7) or (i==6 and j==28) or (i==3 and j==0):
        return '13   /   Cockpit   ·   Halo','Halo' if i!=3 else 'Wind deflector',out
    if i==0:return '12   /   Rear wing and lights','Warning light',out
    if (i==4 and j==1) or (i==4 and .27<Y<1.21 and h1<.39) or (i==7 and .27<Y<1.21 and X>.718 and h1<.40) or (i==14 and X>.748 and h1<.41) or (i==9 and j==18):
        return '08   /   Floor   ·   tunnels & fences','Floor assembly' if j==1 else 'Floor vane '+side(s),out
    if i==6 and j==502:return ('09   /   Transmission and crash structure','Rear fairing',out) if RACE else None
    if i==6 and j==0:return '09   /   Transmission and crash structure','Structural carbon',out
    if (y1< -1.9 and h1>.76) or (i==6 and j==8):
        if y0< -2.14 and h0>.736 and X<.57 and y1< -2.137 and not (i==8 and X<.012):
            out='Rear flap'
        return '12   /   Rear wing and lights','Swan neck' if X<.032 else ('Rear upper element' if out!='Chassis' else 'Endplate & mainplane'),out
    if y0>1.933 and i not in (14,) or (i==14 and y0>1.945 and X>.116 and h1<.416):
        if not RACE:return None
        if i in (6,7,14) and X<.602 and X>.45 and y1<2.55 and y0>2.023 and abs(x1+x0)>.05:
            out='Front flap '+side(s)
        return '06   /   Front wing   ·   27','Leading edge' if X>.75 else 'Aerofoil '+side(s),out
    if (i==6 and j in (27,)) or (i==4 and j in (35,36)) or (i==8 and j==3):return ('01   /   Bodywork   ·   27','Nose assembly',out) if RACE else None
    if (i in (4,6,7,8,9,14) and ((y0>.91 and y1<1.949) or (y1<-.832 and y0>-2.131)) and h1<.646 and X>.095):
        if (min(abs(x0),abs(x1))>.425 and X<.857 and (x0*x1)>0 and (Y>1.2 or Y< -1.43)):
            out='King'+suf
        return '10   /   Suspension and uprights   ·   '+suf,'Brake shroud' if out!='Chassis' else 'Wishbones & links',out
    if i==8 and j in (0,1) or i==9 and j==2:return '09   /   Transmission and crash structure','Exhaust & gearbox',out
    if i==9 and j in (0,4,5):return '15   /   Cockpit   ·   restraint','Seat & column',out
    if not RACE:return None
    if i==14 or i==5:return '17   /   Factory graphics   ·   27','Race number' if i==5 else 'Livery',out
    if i==7 and j==0:return '01   /   Bodywork   ·   27','Monocoque & sidepods',out
    if i==4 and j==2:return '01   /   Bodywork   ·   27','Plenum',out
    return '18   /   Factory fittings   ·   27',label+' fitting',out
def dlpart(i,indices,info,pos,norm,uv,f,slot):
    chapter,name,par=info
    section(chapter)
    if not RACE and i==6 and name=='Structural carbon':
        indices=indices[pos[f[indices],1].max(1)<-1.206]
    idx,inv=np.unique(f[indices].reshape(-1),return_inverse=True)
    v=pos[idx].copy();nm=norm[idx].copy();tex=uv[idx].copy()
    # Align both axles with the dimensional model. Loaded ground radius
    # is rebuilt by the tyre generator instead of preserving negative height.
    raw=v.copy()
    v[:,1]=(v[:,1]+.10385)*(3.4/3.3676)
    v[:,2]+=.034
    nm[:,1]/=(3.4/3.3676)
    if par.startswith('Spin'):
        ft=par[4]=='F';s=1 if par[-1]=='R' else -1
        # Remove the baked front camber from the donor's rim geometry.
        if ft:
            x=raw[:,0]*s-.777;y=raw[:,2]-.32;theta=.0401
            v[:,0]=s*(FX+(x*cos(theta)+y*sin(theta))*.804)
            v[:,2]=RAD+y*cos(theta)-x*sin(theta)
            v[:,1]=1.7+raw[:,1]-1.57994
            nx=nm[:,0]*s;ny=nm[:,2].copy()
            nm[:,0]=s*(nx*cos(theta)+ny*sin(theta))/.804
            nm[:,2]=ny*cos(theta)-nx*sin(theta)
        else:
            v[:,0]=s*(RX+(s*raw[:,0]-.734)*.868)
            nm[:,0]/=.868
            v[:,2]=RAD+raw[:,2]-.3174;v[:,1]=-1.7+raw[:,1]+1.7876
    if not RACE:
        if chapter[:2] in ('13','14','15','16'):v[:,2]-=.04
        if chapter.startswith('10') and par=='Chassis' and raw[:,1].mean()>1.25:
            # Adapt pickup points of the racing chassis to the lower Berlin tub.
            f1=np.clip((.354-abs(raw[:,0]))/.188,0,1)
            v[:,2]-=.073*f1*np.clip((raw[:,2]-.45)/.14,0,1)
            v[:,0]*=1-.17*f1*np.clip((raw[:,2]-.345)/.09,0,1)
        if chapter.startswith('13'):
            v[:,1]+=.016
            v[:,2]-=.012
        if chapter.startswith('16'):
            v[:,1]-=.059
        if name=='Halo' and i==7:
            # Return the outer halo fillet into the show car side instead
            # of leaving an open race-car seam above the intake.
            m=raw[:,1]<.031
            v[m,2]-=np.clip((.03-raw[m,1])/.223,0,1)**2*.104
            v[m,2]-=np.clip((.755-raw[m,2])/.046,0,1)*.026
    base=V(convert(origins[par]))
    v-=np.array(base)
    data=bpy.data.meshes.new(name)
    data.from_pydata(v.tolist(),[],inv.reshape(-1,3).tolist())
    mat=dlmat(i)
    if i==7:
        keys=['Titanium','Black gloss','Fire','Graphite' if not RACE and chapter.startswith('12') else 'White',mat]
        for k in keys:data.materials.append(mats[k])
        data.polygons.foreach_set('material_index',slot[indices].astype('i'))
    else:data.materials.append(mats[mat])
    data.polygons.foreach_set('use_smooth',np.ones(len(indices),dtype='?'))
    layer=data.uv_layers.new(name='UVMap')
    layer.uv.foreach_set('vector',np.ascontiguousarray(tex[inv],dtype='f').flatten())
    data.update()
    nm/=np.maximum(1e-8,np.linalg.norm(nm,axis=1,keepdims=True))
    data.normals_split_custom_set_from_vertices(nm.tolist())
    ob=bpy.data.objects.new(name,data);current.objects.link(ob);ob.parent=groups[par]
    ob['Source part']=sourceMats[i]
    return ob
def bring_in():
    from collections import defaultdict
    for i in sourceMats:
        with np.load(cache/('%02d.npz'%i)) as a:
            pos,f,index,uv,norm=[a[k] for k in ('xyz','faces','index','uv','norm')]
        slot=None
        if i==7:
            # Key off the five swatches of the donor paint palette.
            img=bpy.data.images.get(sourceMats[7]+'.png')
            px=np.empty(len(img.pixels),dtype='f');img.pixels.foreach_get(px)
            xy=(uv[f].mean(1)%1*1024).astype(int)
            rgb=px.reshape(1024,1024,4)[xy[:,1],xy[:,0],:3]
            slot=np.full(len(f),4)
            slot[rgb.max(1)<.06]=1
            slot[(rgb[:,0]>.2)&(rgb[:,0]<.45)&(rgb[:,1]>.2)]=0
            slot[(rgb[:,0]>.6)&(rgb[:,1]<.116)]=2
            slot[rgb.min(1)>.68]=3
        batches=defaultdict(list)
        for j in np.unique(index):
            rows=np.flatnonzero(index==j)
            q=pos[f[rows]].reshape(-1,3)
            info=tagpart(i,int(j),q.min(0),q.max(0))
            if info:batches[info].append(rows)
        for info,rows in batches.items():
            dlpart(i,np.concatenate(rows),info,pos,norm,uv,f,slot)
bring_in()
