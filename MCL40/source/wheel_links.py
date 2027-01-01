"""2026-12-26 · Codex。由 rig.py 启用左、右转向臂和下叉臂后支杆的双端关节。"""


def front_link(tag,stem,label):
    arm=bpy.data.objects['Suspension • '+label+' '+tag]
    assert arm.parent==groups['Chassis'] and arm.matrix_basis==Matrix.Identity(4)
    # 以原件两个端部截面的中心落点作球铰，所有原始三角片、顶点坐标和分裂法线保持不变。
    local=np.empty((len(arm.data.vertices),3),'f')
    arm.data.vertices.foreach_get('co',local.ravel())
    points=np.unique(np.column_stack([local[:,0],local[:,2],-local[:,1]]),axis=0)
    x=np.abs(points[:,0])
    root_points=points[x<.21]
    tip_points=points[(x>.58)&(points[:,2]<(-1.558 if stem=='Lower' else -1.517))]
    assert len(root_points)>=3 and len(tip_points)>=3
    start=V(root_points.mean(axis=0))
    end=V(tip_points.mean(axis=0))
    # 内铰支承在车身，外铰随转向节。Blender 的局部正 Y 轴导出后对应 glTF 的局部负 Z。
    node=group(stem+tag,start,'Chassis')
    joint=group(stem+'Joint'+tag,end,'King'+tag)
    length=(end-start).length
    node.rotation_mode='QUATERNION'
    node.rotation_quaternion=V((0,1,0)).rotation_difference(V(convert(end-start)))
    node['suspension_target']=joint.name
    node['suspension_length']=length
    node['suspension_axis_glTF']=[0.,0.,-1.]
    node.empty_display_size=joint.empty_display_size=.009
    basis=Matrix.Translation(V(convert(start))) @ node.rotation_quaternion.to_matrix().to_4x4()
    arm.parent=node
    arm.matrix_basis=basis.inverted()
    track=node.constraints.new('STRETCH_TO')
    track.name='Outboard ball • '+tag
    track.target=joint
    track.rest_length=length
    track.keep_axis='SWING_Y'
    track.volume='NO_VOLUME'
    # 维修区抬升由车身端和轮端的位置差自动求出，跳过这四件的重复形态键。
    pit_offsets.pop(arm.name)
    # 球头、衬套与止动销分属各自支承端，轮端金属件不随制动轴滚动。
    for pivot,owner,where in [(start,'Chassis','Inboard'),(end,joint.name,'Outboard')]:
        with attach(owner):
            name=where+' • '+stem+' '+tag
            radius=.0094 if stem=='Lower' else .0087
            oval(name+' • ball','Hub • turned steel',pivot,(radius,)*3,steps(18,12,8))
            up=V((0,1,0))
            for key,material,lo,hi,r,n in [
                    ('Seat','Gunmetal',-.0126,-.0053,1.083,18),
                    ('Bush','Wheel • bright cut',.0041,.0097,.945,18),
                    ('Lock','Titanium',.00945,.0123,.718,6),
                    ('Key','Duct',.01221,.01247,.341,6)]:
                rod(name+' • '+key,material,pivot+lo*up,pivot+hi*up,radius*r,n)


section('05  •  Suspension')
for link_tag in ('FL','FR'):
    front_link(link_tag,'Tie','Steering arm')
    front_link(link_tag,'Lower','Lower wishbone rear')
bpy.context.view_layer.update()
