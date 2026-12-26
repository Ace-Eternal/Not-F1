# Plain physical 2x2 twill relief, 2.7 mm tows with fine strands under a resin coat.
n=1024
yy,xx=np.mgrid[0:n,0:n].astype('f')*12/n
i=np.floor(xx);j=np.floor(yy);x=xx-i;y=yy-j
a=(i-j)%4
under=a>=2
across=np.where(under,x,y)
along=np.where(under,(y+(3-a)),(x+a))
weft=(np.sin(np.pi*across).clip(0,1)**.36)*(.18+.82*(np.sin(np.pi*along*.5).clip(0,1)**.44))
lint=np.cos(2*np.pi*across*11+.27*np.sin(4*np.pi*along))
h=weft*(.91+.085*lint)
val=(.21+.7*weft)*np.where(under,.48,.91)*(.86+.14*lint)
pix=np.stack([val,h,weft,np.ones_like(val)],axis=-1).astype('f')
im=bpy.data.images.new('Twill / warp, weft and height',width=n,height=n,alpha=True)
im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(pix.ravel());im.pack()
m=rig['Servo flap / e7e6e3'].active_material
t=m.node_tree;nd=t.nodes;nd.clear()
def node(ty,x,y):
 ob=nd.new(ty);ob.location=x,y;return ob
out=node('ShaderNodeOutputMaterial',600,0);bs=node('ShaderNodeBsdfPrincipled',255,0)
bs.inputs['Roughness'].default_value=.34;bs.inputs['Metallic'].default_value=.45;bs.inputs['Coat Weight'].default_value=.26;bs.inputs['Coat Roughness'].default_value=.2
coord=node('ShaderNodeTexCoord',-1030,0);mp=node('ShaderNodeMapping',-801,0)
mp.inputs['Scale'].default_value=(30.86,30.86,30.86);mp.inputs['Rotation'].default_value[2]=.22
tex=node('ShaderNodeTexImage',-555,0);tex.image=im
sep=node('ShaderNodeSeparateColor',-260,0);bump=node('ShaderNodeBump',0,-262)
bump.inputs['Strength'].default_value=.49;bump.inputs['Distance'].default_value=.00024
shade=node('ShaderNodeVectorMath',-25,100);shade.operation='MULTIPLY';shade.inputs[1].default_value=(.091,.105,.127)
for a,b in [(coord.outputs['Object'],mp.inputs[0]),(mp.outputs[0],tex.inputs[0]),(tex.outputs[0],sep.inputs[0]),(sep.outputs[0],shade.inputs[0]),(sep.outputs[1],bump.inputs['Height']),(shade.outputs[0],bs.inputs[0]),(bump.outputs[0],bs.inputs['Normal']),(bs.outputs[0],out.inputs[0])]:t.links.new(a,b)
