# 2026-12-26 Codex：核对原生工程机位、控制器、贴图与集合
import bpy as b,json,os
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parents[1]
files=['W14/W14','W17/W17','MAC26/MAC26','RB22/RB22','SF26/SF26','R26/R26','R26/R26-27','MP421/MP421','W11/W11','RB20/RB20','X01/UNO-X01','Hall/Vale-Dourado','Circuit/ValeDourado']
def vec(v):return [round(x,4) for x in v]
report={}
for n in files:
 b.ops.wm.open_mainfile(filepath=str(R/(n+'.blend')),use_scripts=False,load_ui=False)
 s=b.context.scene
 def brief(o):return [o.name,o.type,vec(o.matrix_world.translation),vec(o.matrix_world.to_euler()),vec(o.scale),o.hide_render,{k:str(v)[:30] for k,v in o.items()}]
 def lens(o):return [*brief(o)[:4],round(o.data.lens,2),round(o.data.dof.focus_distance,2),round(o.data.dof.aperture_fstop,2)]
 info=dict(roots=[brief(o) for o in s.objects if not o.parent and o.type in ('EMPTY','MESH')][:55],lights=[(o.name,round(o.data.energy,2)) for o in s.objects if o.type=='LIGHT'][:26],lenses=[lens(o) for o in s.objects if o.type=='CAMERA'][:55],spin=[brief(o) for o in s.objects if 'SpinFL' in o.name or o.name in ('Helmet','Pilot','Gloves','Rack')][:12],collections=[(o.name,len(o.objects),o.hide_render)for o in b.data.collections][:60],missing=[im.name for im in b.data.images if not im.packed_file and im.source=='FILE' and not Path(b.path.abspath(im.filepath)).exists()][:20],counts=[len(s.objects),len(b.data.images),sum(len(m.polygons) for m in b.data.meshes)],view=[s.view_settings.look,s.view_settings.exposure])
 print(n,info['counts'],len(info['missing']),flush=True)
 report[n.split('/')[1]]=info
 (D/'meta.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
