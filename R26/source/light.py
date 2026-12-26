def berlin_lighting():
    bg.inputs[0].default_value=(.50,.565,.76,1)
    bg.inputs[1].default_value=.097
    # Low-key motorsport photography. Real area reflections describe the
    # shoulder of the pod, the nose and the second roll of the airbox.
    w=world.node_tree;lp=w.nodes.new('ShaderNodeLightPath');lp.location=(-630,-316)
    mix=w.nodes.new('ShaderNodeMixRGB');mix.location=(-318,72)
    mix.inputs[1].default_value=(.59,.62,.78,1);mix.inputs[2].default_value=(.034,.036,.074,1)
    w.links.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);w.links.new(mix.outputs[0],bg.inputs[0])
    light('Box 01 | ice edge',(-1.9,2.47,1.01),(0,.42,.09),343,6.23,.36,(.78,.844,1))
    light('Box 02 | main silk',(2.3,2.95,-.9),(0,.61,-.68),410,5.76,.621,(1,.966,.931))
    light('Box 03 | rail',(3.4,.91,1.46),(0,.42,.5),122,.282,4.72,(.91,.94,1))
    light('Box 04 | nose',(0,1.62,-4.82),(0,.29,-1.45),83,4.76,.317,(.9,.948,1))
    light('Box 05 | floor key',(0,.21,-5.3),(0,.27,-1.9),84,3.14,.154,(.84,.91,1))
    light('Box 06 | kick',(-3.68,1.03,-1.64),(0,.46,-.42),174,.533,3.56,(.971,.93,.925))
    light('Box 07 | halo',(.05,2.45,-1.84),(0,.74,-.47),58,2.96,.2)
    light('Box 08 | kick back',(.3,1.63,4.83),(0,.57,1.68),243,5.63,.258,(.977,.874,.778))
    light('Box 09 | over',(-.57,4.48,-.312),(0,.25,.15),146,2.79,5.4,(.79,.81,1))
    light('Box 10 | tail',(-3.881,.43,3.09),(0,.4,1.09),19,1.25,.36,(1,.186,.047))
