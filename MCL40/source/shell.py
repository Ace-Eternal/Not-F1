"""2026-12-26 · Codex。以原始三角面和连通片作归属，不把整套碳布或贴花交给运动组。"""
import csv
part('powertrain.py')
SHELL_SECTIONS={
    1:'01  •  Papaya bodywork',2:'02  •  Livery and number',3:'03  •  Floor and diffuser',
    4:'04  •  Front wing',5:'05  •  Suspension',6:'06  •  Rear wing',
    7:'07  •  Monocoque and airbox',8:'08  •  Optics',9:'09  •  Body hardware',
    11:'11B  •  Brake shrouds',12:'12  •  Rain light clusters',13:'13  •  Exhaust',
    15:'15  •  Safety cell and padding',16:'16  •  Harness and seat',17:'17  •  Powertrain'}
# 对照三维截面，逐片识别主翼、两层随动襟翼、涂层、字标、连接扣。
FRONT={
    1:{16,18,35,36}, 2:{5,6,19,20,21,22,23,24},3:{19,20,21,22},4:{22,23,41,44}}
REAR={
    1:{12,27,59,61,62,63,64,65,66,67,69,72,74,75,76,77,78,79,80,82},
    2:{1,2,12,13,14,15,16,17,31,32,155},3:{9,23},4:{11,16}}
KNUCKLE={2,3,4,5,14,15,17,18,66,67,83,84,119,124,125,132,151,152}|set(range(89,115))
ARMS={24:'Pushrod',25:'Pushrod',26:'Lower wishbone rear',27:'Lower wishbone rear',
      28:'Steering arm',29:'Steering arm',38:'Rear upper wishbone',39:'Rear upper wishbone',
      40:'Upper wishbone leading',41:'Upper wishbone leading',42:'Lower wishbone leading',43:'Lower wishbone leading',
      44:'Lower wishbone rear',45:'Lower wishbone rear',46:'Toe link',47:'Toe link',
      50:'Inner track link',51:'Inner track link',86:'Upper arm',88:'Upper arm',
      81:'Trailing arm',87:'Trailing arm',166:'Tether',167:'Driveshaft',168:'Driveshaft',169:'Tether',
      61:'Toe link fairing',62:'Toe link fairing',79:'Toe fairing cap',80:'Toe fairing cap',
      75:'Pushrod',76:'Pushrod',115:'Rear spring link',116:'Rear spring link',157:'Trailing arm cap'}
pit_offsets={}
def track_suspension(d,pos,j):
    # 从内侧摇臂到轮端球头近似刚性斜置。将轮端保留在主销坐标系。
    front=j in {24,25,26,27,28,29,40,41,42,43,50,51,166,169}
    a,b=(.154,.58) if front else (.184,.515)
    if j in (167,168,38,39,44,45,46,47,61,62,79,80):a=.078
    if j in (86,88,75,76,115,116,81,87,157):a=.279
    q=pos.copy();n=d['norm'].copy()
    t=(np.abs(q[:,0])-a)/(b-a)
    q[:,1]+=RIDE*np.clip(t,0,1)
    grad=np.where((t>0)&(t<1),np.sign(q[:,0])*RIDE/(b-a),0)
    n[:,0]-=n[:,1]*grad
    n/=np.maximum(1.e-8,np.linalg.norm(n,axis=1)[:,None])
    return q,n
CLASSIFY=[]
replaced=[]
mounts=[]
mount_catalog=json.loads((ROOT/'checks/fasteners.json').read_text(encoding='utf8'))
def omit(k,j,ids,why):
    claims[k][ids]+=1
    replaced.append([int(k),int(j),len(ids),why])

def panels(k,j,ids):
    # 连续大壳按实物接缝处拆为检修区，保持先前每个顶点及原始面序。
    d=original(k)
    pts=d['pos'][d['tri'][ids]].mean(1)
    x,y,z=pts.T
    a=np.abs(x)
    zones=np.full(len(ids),'',dtype='U54')
    if (k,j)==(3,0):
        zones[:]='Survival cell • outer laminate'
        zones[(z< -1.785)]='Nose • structural shell'
        zones[(z>-.98)&(y<.295)]='Floor • sill and fences'
        zones[(z>.03)&(y>.295)]='Underbody • inner ducts'
        zones[(z>1.20)&(y<.37)]='Diffuser • throat and vanes'
        zones[(z>1.72)&(a<.20)&(y<.6)]='Crash structure • rear'
        zones[(z>1.7)&(y>.75)]='Rear wing • fixed plane'
        for sign in sides:
            zones[(z>1.7)&(y>.336)&(x*sign>.345)&((a>.534)|(y<.779))]='Rear wing • fixed endplate '+side(sign)
        zones[(z>1.72)&(a<.04)&(y>.85)]='Rear wing • actuator pod'
    elif (k,j)==(3,1):
        zones[:]='Front wing • mainplane'
        for sign in sides:
            zones[x*sign>.604]='Front wing • endplate '+side(sign)
    elif (k,j)==(1,0):
        zones[:]='Monocoque • upper shell'
        zones[z< -1.785]='Nose • upper skin'
        zones[(z>-.68)&(z<.12)]='Cockpit shoulders'
        zones[(z>=.12)|(y>.873)]='Engine cover'
        zones[(z>.07)&(y>.88)&(z<.43)]='Rollover • intake'
        item=np.load(ROOT/'work/skin-panels.npy')[ids]
        zones[item==1]='Nose • cover rebates'
        zones[item==2]='Nose • rocker cover'
        zones[item==3]='Nose • steering rack cover'
        zones[item==4]='Nose • antenna cover'
    elif (k,j)==(0,0):
        zones[:]='Halo • side guards'
        zones[(y>.77)|(z<-.667)&(y>.714)]='Halo • titanium arc'
        zones[(y<.735)&(z<-.66)]='Cockpit • coaming'
        zones[(a<.262)&(z>-.307)&(y<.782)|(a<.18)&(z>-.069)&(y<.851)]='Headrest • suede'
    elif (k,j)==(0,1):
        zones[:]='Cooling channel and sidepod'
        zones[z<-.31]='Sidepod • intake and undercut'
        zones[z>.71]='Coke bottle • lower return'
    elif (k,j)==(0,2):
        zones[:]='Floor • tunnels'
        zones[z>1.42]='Diffuser • lower exit'
        zones[(z<-.35)&(a>.6)]='Floor • inlet vanes'
    elif k==4 and j==0:
        zones[d['pos'][d['tri'][ids]][:,:,2].max(1)>-1.865]='Allwyn • Shanghai nose'
    elif k==4 and j in (4,5):
        uv=d['uv'][d['tri'][ids]].mean(1)
        v=2-uv[:,1]
        zones[:]='Mastercard • sidepod'
        zones[v<.70]='Sidepod • omitted centre print'
        zones[v<.4]='Club Avolta • Shanghai'
    elif (k,j)==(12,1):
        zones[z<-.912]='Cell • inner laminate'
    elif k==12 and j in (10,11,15):
        zones=cooling_panels(j,ids)
    elif (k,j)==(2,4):
        zones[d['pos'][d['tri'][ids]][:,:,2].min(1)< -1.827]='Replace • pitot tip'
    elif (k,j)==(2,0):
        zones[:]='Exhaust • bore'
        zones[d['uv'][d['tri'][ids],0].max(1)*2048<607]='Exhaust • outer sweep'
        zones[d['pos'][d['tri'][ids]][:,:,2].max(1)>1.91]='Exhaust • replace outlet'
    for label in np.unique(zones):
        yield str(label),ids[zones==label]

def classify(k,j,lo,hi,label):
    x,y,z=lo
    X,Y,Z=hi
    tag='L' if x+X<0 else 'R'
    suf=('F' if z+Z<0 else 'R')+tag
    owner='Chassis'
    m=names[k]
    if j in FRONT.get(k,set()):
        owner='FrontFlap'+tag
        name={1:'Black paint',2:'Slots and bridge',3:'Medium foil' if j in (19,20) else 'Upper foil',
              4:'Mastercard • lower' if j in (22,23) else 'Mastercard • upper'}[k]
        return 4,'Active front • '+name+' '+tag,owner,m
    if j in REAR.get(k,set()):
        owner='RearFlap'
        if k==1:name='Paint • '+('primary' if j==12 else 'secondary' if j==27 else 'markers')
        if k==2:name='Tip hinges' if j<=2 else 'Slot adjusters'
        if k==3:name='Upper foil' if j==9 else 'Medium foil'
        if k==4:name='ETIHAD'
        return 6,'Active rear • '+name,owner,m
    if k==3 and j in KNUCKLE:
        return 11,'Upright and cooling • '+suf,'King'+suf,'Woven'
    if k==3 and j in ARMS:
        return 5,'Suspension • '+ARMS[j]+' '+suf,owner,'Resin'
    if k==14:return 8,'Glass • '+tag,'Mirror'+tag,'Mirror '+tag
    if k==13:return 8,'Screen • polycarbonate',owner,m
    if k==16:return 8,'T-cam • fluorescent identity',owner,m
    if k==9:
        if j==0:return 12,'Light • centre substrate','RainCentre',m
        if j<3:return 12,'Light • endplate '+tag,'Rain'+tag,m
        return 8,'Mirror • repeater '+tag,owner,m
    if k==15:return 2,('Race number • 1' if j==0 else 'Lando • flag '+tag),owner,('LN1' if j==0 else m)
    if k==10:
        return 16,('Shoulder webbing' if j in (0,1,11,12) else 'Lap webbing' if j in (2,3,6,7) else 'Harness • belt and pull')+' '+tag,owner,m
    if k==11:
        if j in (4,5):return 9,'Service strap • '+tag,owner,'Aluminium'
        return 16,'Harness • buckle and eyelets',owner,'Steel'
    if k==4:
        if label=='Allwyn • Shanghai nose':return 2,label,owner,'ShanghaiAllwyn'
        if j in (60,61):return 2,'Nose • Shanghai '+tag,owner,'ShanghaiNose'
        if j in (74,77,78):
            mark={74:'HaloClub',77:'HaloWork',78:'HaloCat'}[j]
            return 2,'Halo • Shanghai '+mark[4:],owner,mark
        if label.startswith('Club'):m='ShanghaiSide'
        name=label or ('Rear wing • print' if z>1.7 else 'Front wing • print' if Z< -2.03 else
            'Helmet rail • print' if y>.696 and z<.1 else 'Engine • print' if z>.04 else 'Monocoque • print')
        return 2,name+' '+tag,owner,m
    if k==1:
        if label=='Nose • cover rebates':return 1,label,owner,'Papaya seam'
        if 46<=j<=95:return 2,'Deflection markers • '+('Front' if z<0 else 'Rear')+' '+tag,owner,m
        if j==0:return 1,label,owner,m
        if j in (4,5):return 1,'Sidepod • upper skin '+tag,owner,m
        if j in (1,17):return 8,'T-cam • housing',owner,m
        if j in (7,8):return 8,'Mirror • painted shell '+tag,owner,m
        if j==39:return 12,'Impact box • ring','RainCentre',m
        if z>1.68:return 6,('Rear plane • papaya' if j==6 else 'Rear endplate • '+tag),owner,m
        if Z< -2.0:return 4,'Fixed front • paint '+tag,owner,m
        return 1,'Papaya trims '+tag,owner,m
    if k==0:
        if label=='Headrest • suede':return 15,label,owner,'Microfibre'
        if j==0:return 15,label,owner,'Resin' if 'titanium' in label else 'Liner'
        if j in (1,5):return 7,label or 'Thermal duct',owner,'Woven'
        if j==2 or 15<=j<=22:return 3,label or 'Floor • turning vanes '+tag,owner,'Twill mist'
        if j in (3,4) or 6<=j<=13 or j>=25:return 15,'Halo • upper fairing',owner,'Resin'
        return 7,'Outer shell • inserts',owner,m
    if k==3:
        if label:
            chapter=4 if label.startswith('Front wing') else 6 if label.startswith('Rear wing') else 3 if label.startswith(('Floor','Diffuser')) else 7
            return chapter,label,owner,'Carbon' if chapter!=3 else 'Twill mist'
        if j in (7,8,32,33):return 3,'Diffuser • exterior '+tag,owner,'Twill mist'
        if j in (12,13,77,78,82,85):return 8,'Mirror • stem and fairing '+tag,owner,'Resin'
        if j in (6,48,49):return 7,'Airbox • throat and deflectors',owner,'Resin'
        if 133<=j<=150:return 7,'Spine • vents '+tag,owner,'Twill mist'
        if Z< -2.03:return 4,'Front wing • fixed detail '+tag,owner,m
        if (z>1.20 or Z< -1.225) and Y<.646:return 5,'Suspension • clevis '+suf,owner,'Resin'
        if Y<.52:return 3,'Floor • edge structures '+tag,owner,'Twill mist'
        return 7,'Laminate and equipment '+tag,owner,m
    if k==2:
        if j==297:return 8,'T-cam • optical insert',owner,m
        if j==0:return 13,label,'Tailpipe','Soot'
        if j in (4,37,43,44):return 9,'Pitot and aerials',owner,'Graphite' if j==4 else 'Gunmetal'
        if Z< -2.05:return 4,'Front wing • fixed hardware',owner,m
        if z>1.72 and Y>.70:return 6,'Rear wing • fixed hardware',owner,m
        if j in (7,8,27,28,29,30):return 5,'Suspension • bulkhead '+tag,owner,m
        return 9,'Shell • fasteners' if j>=53 else 'Shell • instruments and ports',owner,m
    if k==12:
        if j in (25,57,58,59,60):return 8,'T-cam • base bolts',owner,'Gunmetal'
        if label=='Cell • inner laminate':return 15,label,owner,'Liner'
        if j==0:return 16,'Seat • moulded pan',owner,'Microfibre'
        if j==9:return 15,'Tub • knee pads',owner,'Microfibre'
        if j==1:return 15,'Tub • lower cell',owner,m
        if j==16:return 3,'Underfloor • plank',owner,m
        return engine_identity(j,lo,hi,tag,label)
    return 7,'Trim • small fittings',owner,m

def reprint(obj,material_key):
    # 背面原号牌使用另一组 UV。这里仅改上海站可确定的几个广告载体。
    data=obj.data
    first=data.uv_layers[0]
    old=np.empty((len(data.loops),2),'f')
    first.uv.foreach_get('vector',old.ravel())
    t=(old*[1,-1]+[0,2])*1350
    if material_key=='ShanghaiAllwyn':
        verts=np.array([v.co[:] for v in data.vertices])
        pos=verts[[loop.vertex_index for loop in data.loops]]
        t=np.column_stack((.5-pos[:,0]/.267,(pos[:,1]-1.8595)/.080))
    elif material_key=='ShanghaiSide':
        t=t/[250.,175.]
        # 右侧载体在尾缘比左侧短，给末字母留出抗锯齿宽度。
        if obj.name.endswith(' R'):t[:,0]+=.052
    elif material_key=='ShanghaiNose':
        t=(t-[886,710])/[280,102]
    elif material_key in ('HaloClub','HaloWork','HaloCat'):
        minimum={'HaloClub':[5,1281],'HaloWork':[900,630],'HaloCat':[851,438]}[material_key]
        extent={'HaloClub':[301,40],'HaloWork':[330,46],'HaloCat':[262,36]}[material_key]
        t=(t-minimum)/extent
        # 上缘斜切。保持字形比例，在 288 像素高的 UV 图上补偿 12 像素，保留边缘滤波空间。
        if material_key=='HaloCat':t=.5+(t-.5)*1.093+[0.,12/288]
    else:
        raise ValueError(material_key)
    copy=data.uv_layers.new(name='Source UV')
    copy.uv.foreach_set('vector',old.ravel())
    data.uv_layers[0].uv.foreach_set('vector',np.ascontiguousarray(t*[1,-1]+[0,1],dtype='f').ravel())
    data.uv_layers.active_index=0
    data.uv_layers[0].active_render=True

def bodywork():
    skin=json.loads((ROOT/'checks/skin-layers.json').read_text(encoding='utf8'))
    stop=skin['keep_before']
    for k in [0,1,2,3,4,9,10,11,12,13,14,15,16,17]:
        jobs=defaultdict(list)
        d=original(k)
        pos,tri=world_source(k)
        if k in (1,4,15):
            with np.load(ROOT/'work/film.npz') as film:
                pos=film[f'k{k}'].copy()
            pos[:,1]+=LIFT
        nn=d['norm'].copy()
        if k==12:
            blend_casting_normals(pos,nn,tri[d['index']==2])
            fit_cooler_vanes(d,pos,nn)
            # 中部膝垫原来包住错轴的竖直截面。重新压出槽，留出轴承外圈和轴芯空间。
            vtx=np.unique(tri[d['index']==9])
            x=pos[vtx,0]
            s=np.clip((np.abs(x)-.016)/.049,0.,1.)
            pos[vtx,1]-=.053*(1-s*s*(3.-2.*s))
            nn[vtx,0]-=np.sign(x)*.053/.049*6*s*(1-s)*nn[vtx,1]
            nn[vtx]/=np.maximum(np.linalg.norm(nn[vtx],axis=1)[:,None],1.e-8)
        if k==2:
            # 原连接片与端板几何互相吃入。按 14 个角度的切片结果保留机构余量。
            for j in (1,2,3,5,6,14,15,31,32):
                vtx=np.unique(tri[d['index']==j])
                sign=np.sign(pos[vtx,0])
                if j in (1,2):
                    pos[vtx,0]=sign*.523+(pos[vtx,0]-sign*.523)*.49
                    nn[vtx,0]/=.49
                if j==3:
                    pos[vtx,0]*=.863
                    nn[vtx,0]/=.863
                if j in (5,6):
                    pos[vtx,0]-=sign*.00135
                    pos[vtx,2]-=.0015
                if j in (14,15):
                    pos[vtx,0]-=sign*.0012
                    pos[vtx,1]+=.0008
                if j in (31,32):pos[vtx,0]-=sign*.00165
                nn[vtx]/=np.maximum(np.linalg.norm(nn[vtx],axis=1)[:,None],1.e-8)
        for j in range(int(d['index'].max())+1):
            all_ids=np.flatnonzero(d['index']==j)
            if (k==1 and 29<=j<=32) or (k==3 and 55<=j<=58) or (k==15 and j==1):
                continue
            # 侧箱和 Halo 采用跨区平铺，按验证过的简模原始面序区间分离。
            if k==0 and str(j) in skin['groups']:
                low=all_ids>=stop
                assert int(low.sum())==skin['groups'][str(j)]['low_faces']
                omit(k,j,all_ids[low],'Overlapping LOD • checks/skin-layers.json')
                all_ids=all_ids[~low]
            # 其他材质仅移去通过重心距离、朝向和相同外包络三项检查的低精度叠层。
            if ((k==11 and j in (4,5)) or
                (k==12 and j in (5,6,30,31,47,49)) or k==17):
                low=d['uv'][tri[all_ids],1].mean(1)<=1.
                omit(k,j,all_ids[low],'Overlapping LOD • checks/overlap.json')
                all_ids=all_ids[~low]
            if (k==10 and j>=10) or (k==11 and j in (0,2,7,8,9,10,11)):
                omit(k,j,all_ids,'Occupied belt routing • retain the complete unoccupied set')
                continue
            if k==12 and j in (7,8):
                omit(k,j,all_ids,'Steering • recentered shaft')
                continue
            if k==12 and j in PRIMARY_IDS:
                omit(k,j,all_ids,'Manifold • measured section sweep')
                continue
            if k==12 and j in (10,11):
                # 只替换四边和五边水管的直段，保留两端的原始焊座及冷却板。
                old=np.r_[105:129,139:155,176:186]
                assert len(all_ids)==223
                omit(k,j,all_ids[old],'Cooling • section sweep and collars')
                all_ids=np.delete(all_ids,old)
            if k==2 and j in (50,290):
                omit(k,j,all_ids,'Instruments • open probe and round aerial')
                continue
            if k==2 and j in (9,11,25,35,42,155,156,165,166,168,169,280,281,285,286):
                omit(k,j,all_ids,'Aero • articulated clevis replaces static bridge')
                continue
            if k==4 and j in (1,71,72):
                omit(k,j,all_ids,'Shanghai • blank mainplane and mirror top')
                continue
            if k==4 and j in (51,52,68,70):
                omit(k,j,all_ids,'Shanghai • continuous Dell Technologies on medium foil')
                continue
            for label,ids in panels(k,j,all_ids):
                if label in ('Sidepod • omitted centre print','Exhaust • replace outlet','Exhaust • outer sweep','Mastercard • sidepod','Replace • pitot tip'):
                    omit(k,j,ids,label)
                    continue
                v=d['pos'][tri[ids]].reshape(-1,3)
                task=classify(k,j,v.min(0),v.max(0),label)
                if (k,j)==(2,164):
                    omit(k,j,ids,'Symmetric duplicate • coincident with 02.163')
                    continue
                key=f'{k}.{j}'
                if key in mount_catalog:
                    mounts.append((key,task[2],mount_catalog[key]))
                    omit(k,j,ids,'Hardware • recessed head and socket')
                    continue
                if k==1 and j<46 and task[3]==names[k]:
                    # 逐三角检查四区原色，保留编号圆点使用原纹理。
                    swatch=np.floor((d['uv'][tri[ids]]%1)*2.).astype(int)@[2,1]
                    assert np.all(np.ptp(swatch,axis=1)==0)
                    for color in np.unique(swatch):
                        faces=ids[swatch[:,0]==color]
                        tone=finish_colors[color]
                        job=task[0],task[1]+' • '+tone,task[2],'MCL40 • '+tone
                        jobs[job].extend(faces)
                        CLASSIFY.append([k,j,len(faces),*job])
                    continue
                jobs[task].extend(ids)
                CLASSIFY.append([k,j,len(ids),*task])
        if k in (0,1,2,3,4,9,10,12,14,15):
            shell_faces=tri[:stop] if k==0 else tri
            trees[k]=BVHTree.FromPolygons(pos.tolist(),shell_faces.tolist(),all_triangles=True)
        for (chapter,name,owner,mat),ids in jobs.items():
            section(SHELL_SECTIONS[chapter]+('    /    '+owner[-2:] if chapter==11 else ''))
            adj=pos
            normals=nn if k in (2,12) else None
            if owner.startswith('King'):
                tag=owner[-2:]
                offset=np.array(origins[owner])-np.array(SURVEY['corners'][tag]['source_centre'])
                adj=d['pos']+offset
            if k==3 and name.startswith('Suspension • ') and int(d['index'][ids[0]]) in ARMS:
                adj,normals=track_suspension(d,pos,int(d['index'][ids[0]]))
            obj=import_faces(k,ids,owner,name,mat,adj,normals)
            if k in (4,15) or 'markers' in name or 'fastener' in name:
                obj.visible_shadow=False
            if k==3 and normals is not None:
                a=np.unique(tri[ids])
                pit_offsets[obj.name]=np.c_[pos[a,0],-pos[a,2],pos[a,1]]
            obj['assembly']=chapter
            if mat=='Heat exchanger':core_uv(obj)
            if mat in ('ShanghaiSide','ShanghaiNose','ShanghaiAllwyn','HaloClub','HaloWork','HaloCat'):reprint(obj,mat)
            if chapter==11:obj['brake_cover']=True
    with (ROOT/'checks/shell-ownership.csv').open('w',newline='',encoding='utf8') as out:
        w=csv.writer(out)
        w.writerow(['primitive','island','triangles','chapter','object','parent','material'])
        w.writerows(CLASSIFY)
    (ROOT/'checks/shell-replacements.json').write_text(json.dumps(replaced,indent=2),encoding='utf8')
    print('Body • classified regions',len(CLASSIFY),'replaced',len(replaced),'hardware',len(mounts),flush=True)
bodywork()
