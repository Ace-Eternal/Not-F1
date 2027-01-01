"""2026-12-26 · Codex。逐面清点、导出中立姿态，最后布置摄影棚并打包。"""
def inventory():
    errors=[(k,int((a==0).sum()),int((a>1).sum())) for k,a in claims.items() if (a!=1).any()]
    if errors:raise ValueError(('未归属或重复归属',errors))
    stats={}
    for k,x in claims.items():
        stats[k]=dict(source=len(x),checked=int((x==1).sum()),objects=0,preserved=0)
    order={}
    for name in vectors:
        obj=bpy.data.objects[name]
        data=obj.data
        ids=np.empty((len(data.loop_triangles),3),'i')
        data.loop_triangles.foreach_get('vertices',ids.reshape(-1))
        original_ids=np.empty(len(ids),'i')
        data.attributes['source_triangle'].data.foreach_get('value',original_ids)
        order[name]=np.column_stack((original_ids,ids))
        record=stats[obj['source_index']]
        record['objects']+=1
        record['preserved']+=len(ids)
    summary=dict(primitives=stats,triangles=sum(len(x) for x in claims.values()),
                 preserved=sum(x['preserved'] for x in stats.values()),objects=len(scene.objects),
                 groups=len(groups),model='MCL40')
    (ROOT/'checks/ownership.json').write_text(json.dumps(summary,indent=2))
    print('MCL40 • accounted',summary['triangles'],'retained',summary['preserved'],'objects',summary['objects'],flush=True)
    if os.getenv('EXPORT'):
        np.savez(ROOT/'work/vectors.npz',**vectors)
        np.savez(ROOT/'work/corner_order.npz',**order)
inventory()

def export_vehicle():
    modifiers=[]
    # 曲面倒角的结果也会生成多边形，导出用的三角化放在修改器栈末尾。
    for obj in list(scene.objects):
        if obj.type!='MESH' or not obj.data.uv_layers:continue
        if obj.modifiers or any(poly.loop_total>4 for poly in obj.data.polygons):
            mod=obj.modifiers.new('Tangent triangles','TRIANGULATE')
            modifiers.append((obj,mod))
    dest=ROOT/os.getenv('GLB_PATH','work/Blender.glb')
    bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',export_apply=True,
        export_yup=True,export_animations=False,export_tangents=True,export_cameras=False,
        export_lights=False,export_extras=True,export_image_format='AUTO')
    for obj,mod in modifiers:obj.modifiers.remove(mod)
if os.getenv('EXPORT'):export_vehicle()
part('pit_pose.py')
part('stage.py')
if os.getenv('SAVE'):part('pack.py')
