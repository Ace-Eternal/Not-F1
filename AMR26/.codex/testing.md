# AMR26-14 本地测试
2026-12-26 · Codex · 命令见 ../source/BUILD.md，结论见 ../verification.md。

## checks/unittest.log

~~~text
test_cameras (__main__.AMR26.test_cameras) ... ok
test_evaluated_positions (__main__.AMR26.test_evaluated_positions) ... ok
test_glb_geometry (__main__.AMR26.test_glb_geometry) ... ok
test_material_bindings (__main__.AMR26.test_material_bindings) ... ok
test_node_tree (__main__.AMR26.test_node_tree) ... ok
test_offline (__main__.AMR26.test_offline) ... ok
test_rig (__main__.AMR26.test_rig) ... ok
test_roundtrip (__main__.AMR26.test_roundtrip) ... ok
test_service (__main__.AMR26.test_service) ... ok
test_sources (__main__.AMR26.test_sources) ... ok
test_textures (__main__.AMR26.test_textures) ... ok
test_travel (__main__.AMR26.test_travel) ... ok

----------------------------------------------------------------------
Ran 12 tests in 13.141s

OK
~~~

## checks/validator.log

~~~text
AMR26 0 errors 0 warnings {
  UNUSED_MESH_TANGENT: [
    45,
    '/meshes/3/primitives/0/attributes/TANGENT',
    'Tangents are not used because the material has no normal texture.'
  ],
  UNUSED_OBJECT: [
    19,
    '/meshes/32/primitives/0/attributes/TEXCOORD_0',
    'This object may be unused.'
  ],
  IMAGE_NPOT_DIMENSIONS: [
    1,
    '/images/23',
    'Image has non-power-of-two dimensions: 1024x576.'
  ]
}
~~~

## checks/interior.log

~~~text
PASS LED_01..15 • 6.19 mm
PASS mirror_L • UV [0,1] • 32
PASS mirror_R • UV [0,1] • 32
PASS LCD_14 • UV [0,1] • 25
PASS old LCD/KERS absent, legends attached
~~~

## checks/compare.log

~~~text
alignment 2 [
  [ 3967, 2231, 1244.4375, 699.984375 ],
  [ 1920, 1080, 1244.4375, 699.984375 ]
]
alignment 1 [
  [ 3778, 2126, 1244.4375, 699.984375 ],
  [ 1920, 1080, 1244.4375, 699.984375 ]
]
alignment 0 [
  [ 4408, 2479, 1244.4375, 699.984375 ],
  [ 1920, 1080, 1244.4375, 699.984375 ]
]
alignment 3 [
  [ 1920, 1080, 1244.4375, 699.984375 ],
  [ 1920, 1080, 1244.4375, 699.984375 ]
]
alignment 4 [
  [ 1920, 1080, 1244.4375, 699.984375 ],
  [ 1920, 1080, 1244.4375, 699.984375 ]
]
alignment 5 [
  [ 1920, 1080, 1244.4375, 699.984375 ],
  [ 1920, 1080, 1244.4375, 699.984375 ]
]
decoded 41
PASS
~~~

## viewer/checks/offline.log

~~~text
{"browser":"159.0.8154.113"}
{"sha256":"dc0ba63344451f61a1b62640ed489aec7a2f28eff1e0266120eb992bc2666261"}
{"initial":{"wheelNDC":[[-0.026294932304142336,0.007595117113807532,0.9983657334443482],[0.06743880134591415,0.14258594315525813,0.9984206090094327]],"shot":"全车","camera":[5.17,2.56,6.029999999999999],"lighting":0,"playing":false,"draws":1,"loadMs":6878,"stages":[["正在解压离线模型",619],["正在载入网格与贴图",1267],["正在布置灯光与反射",1922],["正在准备车漆、碳纤维与镜面",2410],["正在生成首帧",3580]],"rain":true,"rainCount":1,"service":false,"corner":"fl","removed":[],"hubs":{"fl":[9,9,9],"fr":[9,9,9],"rl":[9,9,9],"rr":[9,9,9]},"triangles":439508,"calls":182,"fps":0,"history":[],"gpu":"ANGLE (NVIDIA, NVIDIA GeForce RTX 4060 (0x00002882) Direct3D11 vs_5_0 ps_5_0, D3D11)","resolution":[1843,943],"instruments":{"speed":0,"aero":0,"gear":0,"rpm":3500,"lit":0,"soc":94,"panelCount":1,"diodes":15,"flags":6},"mirrors":[{"name":"mirror_L","center":[0.5923033952713013,0.790199875831604,0.4131990522146225],"normal":[-0.3941747985859038,0.005956435127445754,-0.919016185407164],"ray":[0.27067973399575473,0.024488347168268424,-0.9623579388444583],"passes":2,"colors":1207,"hash":136110427},{"name":"mirror_R","center":[-0.5923033952713013,0.790199875831604,0.4131990522146225],"normal":[0.3941747985859038,0.005956435127445754,-0.919016185407164],"ray":[-0.27067973399575473,0.024488347168268424,-0.9623579388444583],"passes":2,"colors":1300,"hash":813846225}],"links":[{"Travel":0},{"Travel":0},{"Left":0,"Right":0}],"pivots":{"steering_wheel":0,"steer_fl":0,"steer_fr":0,"wheel_fl":0,"wheel_fr":0,"wheel_rl":0,"wheel_rr":0,"front_flap":0,"drs_flap":0}}}
{"screenshot":"view0"}
{"shiftThresholds":[[0,0,3500,0],[1,1,3591,0],[99,1,12500,15],[100,2,10216,6],[134,2,12500,15],[135,3,10605,7],[171,3,12500,15],[172,4,11051,9],[205,4,12500,15],[206,5,11225,10],[240,5,12500,15],[241,6,11474,11],[272,6,12500,15],[273,7,11717,12],[299,7,12500,15],[300,8,11441,11],[340,8,12500,15],[0,0,3500,0]]}
{"screenshot":"sun"}
{"screenshot":"dark"}
{"screenshot":"outdoor"}
{"screenshot":"runway"}
{"outdoor":[{"name":"mirror_L","center":[0.5923033952713013,0.790199875831604,0.4131990522146225],"normal":[-0.3941747985859038,0.005956435127445754,-0.919016185407164],"ray":[0.27067973399575435,0.024488347168268414,-0.9623579388444583],"passes":6,"colors":15360,"hash":101031690},{"name":"mirror_R","center":[-0.5923033952713013,0.790199875831604,0.4131990522146225],"normal":[0.3941747985859038,0.005956435127445754,-0.919016185407164],"ray":[-0.27067973399575473,0.02448834716826842,-0.9623579388444583],"passes":6,"colors":14557,"hash":4210506996}]}
{"screenshot":"runwayMirror"}
{"screenshot":"view1"}
{"screenshot":"view2"}
{"screenshot":"view3"}
{"screenshot":"view4"}
{"screenshot":"view9"}
{"screenshot":"rainOff"}
{"screenshot":"view10"}
{"screenshot":"view11"}
{"screenshot":"view12"}
{"screenshot":"view13"}
{"screenshot":"view14"}
{"screenshot":"service"}
{"removed":{"corner":"fl","parts":["HubNut_fl_·_DLC_•_charcoal","HubNut_fl_·_Turned_titanium","LipCut_fl_·_Turned_titanium","LockDogs_fl_·_DLC_•_charcoal","SidewallRibs_fl_·_Vulcanized_shoulder","SpunLip_fl_·_DLC_•_charcoal","wheel_fl_·_force_india_wheel","wheel_fl_·_sidewall010","wheel_fl_·_tread_medium010"],"hubs":{"fl":[9,0,9],"fr":[9,9,9],"rl":[9,9,9],"rr":[9,9,9]}}}
{"screenshot":"service-fr"}
{"removed":{"corner":"fr","parts":["HubNut_fr_·_DLC_•_charcoal","HubNut_fr_·_Turned_titanium","LipCut_fr_·_Turned_titanium","LockDogs_fr_·_DLC_•_charcoal","SidewallRibs_fr_·_Vulcanized_shoulder","SpunLip_fr_·_DLC_•_charcoal","wheel_fr_·_force_india_wheel","wheel_fr_·_sidewall010","wheel_fr_·_tread_medium010"],"hubs":{"fl":[9,9,9],"fr":[9,0,9],"rl":[9,9,9],"rr":[9,9,9]}}}
{"screenshot":"service-rl"}
{"removed":{"corner":"rl","parts":["HubNut_rl_·_DLC_•_charcoal","HubNut_rl_·_Turned_titanium","LipCut_rl_·_Turned_titanium","LockDogs_rl_·_DLC_•_charcoal","SidewallRibs_rl_·_Vulcanized_shoulder","SpunLip_rl_·_DLC_•_charcoal","wheel_rl_·_force_india_wheel","wheel_rl_·_sidewall010","wheel_rl_·_tread_medium010"],"hubs":{"fl":[9,9,9],"fr":[9,9,9],"rl":[9,0,9],"rr":[9,9,9]}}}
{"screenshot":"service-rr"}
{"removed":{"corner":"rr","parts":["HubNut_rr_·_DLC_•_charcoal","HubNut_rr_·_Turned_titanium","LipCut_rr_·_Turned_titanium","LockDogs_rr_·_DLC_•_charcoal","SidewallRibs_rr_·_Vulcanized_shoulder","SpunLip_rr_·_DLC_•_charcoal","wheel_rr_·_force_india_wheel","wheel_rr_·_sidewall010","wheel_rr_·_tread_medium010"],"hubs":{"fl":[9,9,9],"fr":[9,9,9],"rl":[9,9,9],"rr":[9,0,9]}}}
{"screenshot":"view15"}
{"screenshot":"view16"}
{"screenshot":"view17"}
{"screenshot":"aero17"}
{"screenshot":"view18"}
{"screenshot":"aero18"}
{"screenshot":"view5"}
{"screenshot":"wing"}
{"screenshot":"view6"}
{"screenshot":"pilotLock"}
{"projection":[[6,-124,-0.2242,-0.8473,0.1857,0.1663],[6,-90,-0.1617,-0.805,0.0962,0.195],[6,-45,-0.2372,-0.8094,0.2139,0.1964],[6,0,-0.3403,-0.8935,0.3403,0.0073],[6,45,-0.2139,-0.8094,0.2372,0.1964],[6,90,-0.0962,-0.805,0.1617,0.195],[6,124,-0.1857,-0.8473,0.2242,0.1663],[7,-124,-0.3328,-0.8121,0.267,0.6736],[7,-90,-0.2369,-0.7588,0.1446,0.6942],[7,-45,-0.3488,-0.7469,0.3201,0.754],[7,0,-0.5939,-0.6847,0.5939,0.8429],[7,45,-0.3201,-0.7469,0.3488,0.754],[7,90,-0.1446,-0.7588,0.2369,0.6942],[7,124,-0.267,-0.8121,0.3328,0.6736],[15,-124,-0.2267,-0.6777,0.2904,0.5603],[15,-90,-0.131,-0.6747,0.2038,0.5753],[15,-45,-0.2627,-0.6957,0.3112,0.6132],[15,0,-0.4815,-0.696,0.5313,0.7132],[15,45,-0.2581,-0.6486,0.2848,0.6274],[15,90,-0.1854,-0.6786,0.1281,0.5695],[15,124,-0.2453,-0.6938,0.2417,0.553]]}
{"screenshot":"view7"}
{"screenshot":"rev"}
{"active":{"wheelNDC":[[-0.593861493320052,-0.6846805445676384,0.9477126533558455],[0.5938614933200519,0.8429140616530814,0.9651324522792195]],"shot":"方向盘","camera":[3.453503973595531e-17,0.6809999999999999,0.11500000000000044],"lighting":0,"playing":false,"draws":73,"loadMs":6878,"stages":[["正在解压离线模型",619],["正在载入网格与贴图",1267],["正在布置灯光与反射",1922],["正在准备车漆、碳纤维与镜面",2410],["正在生成首帧",3580]],"rain":true,"rainCount":1,"service":false,"corner":"fl","removed":[],"hubs":{"fl":[9,9,9],"fr":[9,9,9],"rl":[9,9,9],"rr":[9,9,9]},"triangles":332288,"calls":121,"fps":0,"history":[],"gpu":"ANGLE (NVIDIA, NVIDIA GeForce RTX 4060 (0x00002882) Direct3D11 vs_5_0 ps_5_0, D3D11)","resolution":[1843,811],"instruments":{"speed":340,"aero":100,"gear":8,"rpm":12500,"lit":15,"soc":70,"panelCount":1,"diodes":15,"flags":6},"mirrors":[{"name":"mirror_L","center":[0.5923033952713013,0.790199875831604,0.4131990522146225],"normal":[-0.3941747985859038,0.005956435127445754,-0.919016185407164],"ray":[0.2867468095057388,0.17146891222909122,-0.9425363013578054],"passes":64,"colors":246,"hash":6110223},{"name":"mirror_R","center":[-0.5923033952713013,0.790199875831604,0.4131990522146225],"normal":[0.3941747985859038,0.005956435127445754,-0.919016185407164],"ray":[-0.2867468095057388,0.17146891222909122,-0.9425363013578054],"passes":64,"colors":308,"hash":1398562182}],"links":[{"Travel":1},{"Travel":1},{"Left":0,"Right":0}],"pivots":{"steering_wheel":0,"steer_fl":0,"steer_fr":0,"wheel_fl":1.5707963267948966,"wheel_fr":1.5707963267948966,"wheel_rl":1.5707963267948966,"wheel_rr":1.5707963267948966,"front_flap":-0.15,"drs_flap":-0.25}}}
{"screenshot":"left"}
{"screenshot":"right"}
{"screenshot":"view8"}
{"mirrorMove":[{"name":"mirror_L","center":[0.5923033952713013,0.790199875831604,0.4131990522146225],"normal":[-0.3941747985859038,0.005956435127445754,-0.919016185407164],"ray":[0.08391074057362713,-0.00014731354585317824,-0.996473264024231],"passes":70,"colors":4383,"hash":3439718374},{"name":"mirror_R","center":[-0.5923033952713013,0.790199875831604,0.4131990522146225],"normal":[0.3941747985859038,0.005956435127445754,-0.919016185407164],"ray":[-0.23208238755803334,0.0010042666458780494,-0.9726956136602379],"passes":70,"colors":1449,"hash":88779456}]}
{"demo":{"wheelNDC":[[-0.01687717709108993,-0.02843775089119382,0.9983677172112788],[0.05893385875083024,0.16914251813002468,0.9984219899048252]],"shot":"全车","camera":[5.17,2.56,6.029999999999999],"lighting":0,"playing":false,"draws":490,"loadMs":6878,"stages":[["正在解压离线模型",619],["正在载入网格与贴图",1267],["正在布置灯光与反射",1922],["正在准备车漆、碳纤维与镜面",2410],["正在生成首帧",3580]],"rain":true,"rainCount":1,"service":false,"corner":"fl","removed":[],"hubs":{"fl":[9,9,9],"fr":[9,9,9],"rl":[9,9,9],"rr":[9,9,9]},"triangles":439508,"calls":182,"fps":109.8,"history":[110.7,69,103,109.8],"gpu":"ANGLE (NVIDIA, NVIDIA GeForce RTX 4060 (0x00002882) Direct3D11 vs_5_0 ps_5_0, D3D11)","resolution":[1843,943],"instruments":{"speed":178,"aero":0,"gear":4,"rpm":11315,"lit":10,"soc":82,"panelCount":1,"diodes":15,"flags":6},"mirrors":[{"name":"mirror_L","center":[0.5923033952713013,0.790199875831604,0.4131990522146225],"normal":[-0.3941747985859038,0.005956435127445754,-0.919016185407164],"ray":[0.08391074057362713,-0.00014731354585317824,-0.996473264024231],"passes":72},{"name":"mirror_R","center":[-0.5923033952713013,0.790199875831604,0.4131990522146225],"normal":[0.3941747985859038,0.005956435127445754,-0.919016185407164],"ray":[-0.23208238755803334,0.0010042666458780494,-0.9726956136602379],"passes":72}],"links":[{"Travel":0},{"Travel":0},{"Left":0,"Right":0.49193548387096775}],"pivots":{"steering_wheel":1.0625806451612905,"steer_fl":-0.1418099829275026,"steer_fr":-0.15011040970445216,"wheel_fl":4.171336912266447,"wheel_fr":4.171336912266447,"wheel_rl":4.171336912266447,"wheel_rr":4.171336912266447,"front_flap":0,"drs_flap":0}}}
{"meanFps":98.1}
{"onboard":{"resolution":[1843,811],"sample":[102.5,59.3,88.5],"meanFps":83.4,"mirrorPasses":68}}
{"screenshot":"mobile"}
{"screenshot":"mobileWheel"}
{"screenshot":"mobileAxle"}
{"status":"PASS"}
~~~

## work/reloadBlend.log

~~~text
00:01.547  blend            | Read blend: "D:\iscas2025\code\Not-F1\AMR26\AMR26.blend"
PASS Service enabled and restored | all four spindle cores and rotors retained
PASS 3500 RPM 0 LEDs 0.0 rain {'lcd_open.png': 0.0, 'lcd_pit.png': 1.0}
PASS 8764 RPM 0 LEDs 4.5 rain {'lcd_open.png': 0.0, 'lcd_pit.png': 0.0}
PASS 8765 RPM 1 LEDs 0.0 rain {'lcd_open.png': 1.0, 'lcd_pit.png': 0.0}
PASS 12500 RPM 15 LEDs 4.5 rain {'lcd_open.png': 1.0, 'lcd_pit.png': 0.0}
PASS 11838 RPM 12 LEDs 3.06 rain {'lcd_open.png': 0.0, 'lcd_pit.png': 0.0}
PASS blend.json 438500 [[-0.9581869840621948, -2.7322659492492676, -5.999999848427251e-05], [0.9581869840621948, 2.6990299224853516, 1.2118380069732666], [1.9163739681243896, 5.431295871734619, 1.2118979692459106]] 3.398967 {'fl': 0.353339, 'fr': 0.353339, 'rl': 0.354291, 'rr': 0.35429}
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
~~~

## work/reloadGLB.log

~~~text
18:22:40 | INFO: Data are loaded, start creating Blender stuff
18:22:40 | INFO: Blender create Mesh node AeroLock
18:22:40 | INFO: Blender create Mesh node AeroLock.002
18:22:40 | INFO: Blender create Mesh node AeroLock.001
18:22:40 | INFO: Blender create Mesh node body · chrome.008
18:22:40 | INFO: Blender create Mesh node body · force_india_carbon1
18:22:41 | INFO: Blender create Mesh node body · force_india_carbon2
18:22:41 | INFO: Blender create Mesh node body · force_india_carbon3
18:22:41 | INFO: Blender create Mesh node body · force_india_color
18:22:41 | INFO: Blender create Mesh node body · force_india_decals
18:22:41 | INFO: Blender create Mesh node body · force_india_detail
18:22:41 | INFO: Blender create Mesh node body · force_india_number_14
18:22:41 | INFO: Blender create Mesh node body · force_india_paint
18:22:41 | INFO: Blender create Mesh node body · generics2.002
18:22:41 | INFO: Blender create Mesh node body · glass.003
18:22:41 | INFO: Blender create Mesh node body · gp21_cinture.007
18:22:42 | INFO: Blender create Mesh node body · rear_light_2.010
18:22:42 | INFO: Blender create Mesh node Bush
18:22:42 | INFO: Blender create Mesh node Clevis
18:22:42 | INFO: Blender create Mesh node Cockpit • Hard anodized • graphite
18:22:42 | INFO: Blender create Mesh node Cockpit • Hardware • Ti
18:22:42 | INFO: Blender create Mesh node Cockpit • Seals • EPDM
18:22:42 | INFO: Blender create Mesh node Cockpit • SW • microfibre
18:22:42 | INFO: Blender create Mesh node Dzus.001
18:22:42 | INFO: Blender create Mesh node Dzus
18:22:42 | INFO: Blender create Mesh node Marker
18:22:42 | INFO: Blender create Mesh node Marker.001
18:22:42 | INFO: Blender create Mesh node Pin.001
18:22:42 | INFO: Blender create Mesh node Pin
18:22:42 | INFO: Blender create Mesh node RainCells
18:22:42 | INFO: Blender create Mesh node RainHousing
18:22:42 | INFO: Blender create Mesh node RainHousing.001
18:22:42 | INFO: Blender create Mesh node RainHousing.002
18:22:42 | INFO: Blender create Mesh node body · force_india_mirror_left
18:22:42 | INFO: Blender create Mesh node Socket
18:22:42 | INFO: Blender create Mesh node Socket.001
18:22:42 | INFO: Blender create Mesh node Spots
18:22:42 | INFO: Blender create Mesh node Tailpipe
18:22:42 | INFO: Blender create Mesh node Tailpipe.001
18:22:42 | INFO: Blender create Mesh node Tailpipe.002
18:22:42 | INFO: Blender create Mesh node Tailpipe.003
18:22:42 | INFO: Blender create Mesh node AeroLock.003
18:22:42 | INFO: Blender create Mesh node AeroLock.005
18:22:42 | INFO: Blender create Mesh node AeroLock.004
18:22:42 | INFO: Blender create Mesh node Bush.001
18:22:42 | INFO: Blender create Mesh node Clevis.001
18:22:42 | INFO: Blender create Mesh node drs_flap · force_india_carbon1
18:22:42 | INFO: Blender create Mesh node drs_flap · force_india_decals
18:22:42 | INFO: Blender create Mesh node drs_flap · force_india_detail
18:22:42 | INFO: Blender create Mesh node drs_flap · force_india_paint
18:22:42 | INFO: Blender create Mesh node Pin.003
18:22:42 | INFO: Blender create Mesh node Pin.002
18:22:42 | INFO: Blender create Mesh node Bush.002
18:22:42 | INFO: Blender create Mesh node Clevis.002
18:22:42 | INFO: Blender create Mesh node front_flap · force_india_carbon2
18:22:42 | INFO: Blender create Mesh node front_flap · force_india_decals
18:22:42 | INFO: Blender create Mesh node front_flap · force_india_detail
18:22:42 | INFO: Blender create Mesh node Pin.005
18:22:42 | INFO: Blender create Mesh node Pin.004
18:22:42 | INFO: Blender create Mesh node front_linkage · force_india_detail
18:22:42 | INFO: Blender create Mesh node rear_linkage · force_india_detail
18:22:42 | INFO: Blender create Mesh node BrakeBell_fl
18:22:42 | INFO: Blender create Mesh node BrakeBell_fl.001
18:22:42 | INFO: Blender create Mesh node BrakeBell_fl.003
18:22:42 | INFO: Blender create Mesh node BrakeBell_fl.002
18:22:42 | INFO: Blender create Mesh node HubNut_fl
18:22:42 | INFO: Blender create Mesh node HubNut_fl.001
18:22:42 | INFO: Blender create Mesh node LipCut_fl
18:22:42 | INFO: Blender create Mesh node LockDogs_fl
18:22:42 | INFO: Blender create Mesh node RotorVanes_fl
18:22:42 | INFO: Blender create Mesh node SidewallRibs_fl
18:22:42 | INFO: Blender create Mesh node Spindle_fl.001
18:22:42 | INFO: Blender create Mesh node Spindle_fl
18:22:42 | INFO: Blender create Mesh node SpunLip_fl
18:22:42 | INFO: Blender create Mesh node wheel_fl · discs.011
18:22:42 | INFO: Blender create Mesh node wheel_fl · force_india_wheel
18:22:42 | INFO: Blender create Mesh node wheel_fl · sidewall.010
18:22:42 | INFO: Blender create Mesh node wheel_fl · Spindle_core
18:22:42 | INFO: Blender create Mesh node wheel_fl · tread_medium.010
18:22:42 | INFO: Blender create Mesh node Bearing_fl
18:22:42 | INFO: Blender create Mesh node HubCarrier_fl
18:22:42 | INFO: Blender create Mesh node upright_fl · force_india_carbon1
18:22:42 | INFO: Blender create Mesh node upright_fl · force_india_carbon2
18:22:42 | INFO: Blender create Mesh node BrakeBell_fr
18:22:42 | INFO: Blender create Mesh node BrakeBell_fr.001
18:22:42 | INFO: Blender create Mesh node BrakeBell_fr.003
18:22:42 | INFO: Blender create Mesh node BrakeBell_fr.002
18:22:42 | INFO: Blender create Mesh node HubNut_fr
18:22:42 | INFO: Blender create Mesh node HubNut_fr.001
18:22:42 | INFO: Blender create Mesh node LipCut_fr
18:22:42 | INFO: Blender create Mesh node LockDogs_fr
18:22:42 | INFO: Blender create Mesh node RotorVanes_fr
18:22:42 | INFO: Blender create Mesh node SidewallRibs_fr
18:22:42 | INFO: Blender create Mesh node Spindle_fr.001
18:22:42 | INFO: Blender create Mesh node Spindle_fr
18:22:42 | INFO: Blender create Mesh node SpunLip_fr
18:22:42 | INFO: Blender create Mesh node wheel_fr · discs.011
18:22:42 | INFO: Blender create Mesh node wheel_fr · force_india_wheel
18:22:42 | INFO: Blender create Mesh node wheel_fr · sidewall.010
18:22:42 | INFO: Blender create Mesh node wheel_fr · Spindle_core
18:22:42 | INFO: Blender create Mesh node wheel_fr · tread_medium.010
18:22:43 | INFO: Blender create Mesh node Bearing_fr
18:22:43 | INFO: Blender create Mesh node HubCarrier_fr
18:22:43 | INFO: Blender create Mesh node upright_fr · force_india_carbon1
18:22:43 | INFO: Blender create Mesh node upright_fr · force_india_carbon2
18:22:43 | INFO: Blender create Mesh node steering_wheel · generic_lcd.001 • high
18:22:43 | INFO: Blender create Mesh node LED_01
18:22:43 | INFO: Blender create Mesh node LED_02
18:22:43 | INFO: Blender create Mesh node LED_03
18:22:43 | INFO: Blender create Mesh node LED_04
18:22:43 | INFO: Blender create Mesh node LED_05
18:22:43 | INFO: Blender create Mesh node LED_06
18:22:43 | INFO: Blender create Mesh node LED_07
18:22:43 | INFO: Blender create Mesh node LED_08
18:22:43 | INFO: Blender create Mesh node LED_09
18:22:43 | INFO: Blender create Mesh node LED_10
18:22:43 | INFO: Blender create Mesh node LED_11
18:22:43 | INFO: Blender create Mesh node LED_12
18:22:43 | INFO: Blender create Mesh node LED_13
18:22:43 | INFO: Blender create Mesh node LED_14
18:22:43 | INFO: Blender create Mesh node LED_15
18:22:43 | INFO: Blender create Mesh node steering_wheel · force_india_carbon4 • high
18:22:43 | INFO: Blender create Mesh node Connector • PEEK
18:22:43 | INFO: Blender create Mesh node FLAG_L1
18:22:43 | INFO: Blender create Mesh node FLAG_L2
18:22:43 | INFO: Blender create Mesh node FLAG_L3
18:22:43 | INFO: Blender create Mesh node FLAG_R1
18:22:43 | INFO: Blender create Mesh node FLAG_R2
18:22:43 | INFO: Blender create Mesh node FLAG_R3
18:22:43 | INFO: Blender create Mesh node Hard anodized • graphite
18:22:43 | INFO: Blender create Mesh node Hardware • Ti
18:22:43 | INFO: Blender create Mesh node Harness • contact gold
18:22:43 | INFO: Blender create Mesh node steering_wheel · force_india_sw_decals • high
18:22:43 | INFO: Blender create Mesh node Seals • EPDM
18:22:43 | INFO: Blender create Mesh node steering_wheel · force_india_steeringwheel • high
18:22:43 | INFO: Blender create Mesh node suspension · force_india_carbon2
18:22:43 | INFO: Blender create Mesh node Bearing_rl
18:22:43 | INFO: Blender create Mesh node HubCarrier_rl
18:22:43 | INFO: Blender create Mesh node upright_rl · force_india_carbon1
18:22:43 | INFO: Blender create Mesh node upright_rl · force_india_carbon2
18:22:43 | INFO: Blender create Mesh node upright_rl · force_india_detail
18:22:43 | INFO: Blender create Mesh node Bearing_rr
18:22:43 | INFO: Blender create Mesh node HubCarrier_rr
18:22:43 | INFO: Blender create Mesh node upright_rr · force_india_carbon1
18:22:43 | INFO: Blender create Mesh node upright_rr · force_india_carbon2
18:22:43 | INFO: Blender create Mesh node upright_rr · force_india_detail
18:22:43 | INFO: Blender create Mesh node BrakeBell_rl
18:22:43 | INFO: Blender create Mesh node BrakeBell_rl.001
18:22:43 | INFO: Blender create Mesh node BrakeBell_rl.003
18:22:43 | INFO: Blender create Mesh node BrakeBell_rl.002
18:22:43 | INFO: Blender create Mesh node HubNut_rl
18:22:43 | INFO: Blender create Mesh node HubNut_rl.001
18:22:43 | INFO: Blender create Mesh node LipCut_rl
18:22:43 | INFO: Blender create Mesh node LockDogs_rl
18:22:43 | INFO: Blender create Mesh node RotorVanes_rl
18:22:43 | INFO: Blender create Mesh node SidewallRibs_rl
18:22:43 | INFO: Blender create Mesh node Spindle_rl.001
18:22:43 | INFO: Blender create Mesh node Spindle_rl
18:22:43 | INFO: Blender create Mesh node SpunLip_rl
18:22:43 | INFO: Blender create Mesh node wheel_rl · discs.011
18:22:43 | INFO: Blender create Mesh node wheel_rl · force_india_wheel
18:22:43 | INFO: Blender create Mesh node wheel_rl · sidewall.010
18:22:43 | INFO: Blender create Mesh node wheel_rl · Spindle_core
18:22:43 | INFO: Blender create Mesh node wheel_rl · tread_medium.010
18:22:43 | INFO: Blender create Mesh node BrakeBell_rr
18:22:43 | INFO: Blender create Mesh node BrakeBell_rr.001
18:22:43 | INFO: Blender create Mesh node BrakeBell_rr.003
18:22:43 | INFO: Blender create Mesh node BrakeBell_rr.002
18:22:43 | INFO: Blender create Mesh node HubNut_rr
18:22:43 | INFO: Blender create Mesh node HubNut_rr.001
18:22:43 | INFO: Blender create Mesh node LipCut_rr
18:22:43 | INFO: Blender create Mesh node LockDogs_rr
18:22:44 | INFO: Blender create Mesh node RotorVanes_rr
18:22:44 | INFO: Blender create Mesh node SidewallRibs_rr
18:22:44 | INFO: Blender create Mesh node Spindle_rr.001
18:22:44 | INFO: Blender create Mesh node Spindle_rr
18:22:44 | INFO: Blender create Mesh node SpunLip_rr
18:22:44 | INFO: Blender create Mesh node wheel_rr · discs.011
18:22:44 | INFO: Blender create Mesh node wheel_rr · force_india_wheel
18:22:44 | INFO: Blender create Mesh node wheel_rr · sidewall.010
18:22:44 | INFO: Blender create Mesh node wheel_rr · Spindle_core
18:22:44 | INFO: Blender create Mesh node wheel_rr · tread_medium.010
18:22:44 | INFO: glTF import finished in 3.23s
PASS glb.json 438500 [[-0.9581869840621948, -2.7322659492492676, -5.999999848427251e-05], [0.9581869840621948, 2.6990299224853516, 1.2118380069732666], [1.9163739681243896, 5.431295871734619, 1.2118979692459106]] 3.398967 {'fl': 0.353339, 'fr': 0.353339, 'rl': 0.354291, 'rr': 0.35429}
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
~~~

## work/sweepFinal.log

~~~text
00:01.047  blend            | Read blend: "D:\iscas2025\code\Not-F1\AMR26\AMR26.blend"
0 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': -0.06, 'wheel_fr': -0.057, 'wheel_rl': 0.002, 'wheel_rr': 0.002} [[0.3894500136375427, 0.06004999950528145, 0.2914400100708008], [0.6389999985694885, 0.5316200256347656, 0.4364599883556366]]
1 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': -0.089, 'wheel_fr': -0.086, 'wheel_rl': 0.013, 'wheel_rr': 0.012} [[0.40685001015663147, 0.06185000017285347, 0.28949999809265137], [0.6276199817657471, 0.5382099747657776, 0.43775999546051025]]
2 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': 0.015, 'wheel_fr': 0.017, 'wheel_rl': 0.098, 'wheel_rr': 0.098} [[0.42774999141693115, 0.06363999843597412, 0.28821998834609985], [0.611739993095398, 0.5394399762153625, 0.43852001428604126]]
3 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': 0.066, 'wheel_fr': 0.068, 'wheel_rl': 0.1, 'wheel_rr': 0.1} [[0.43163999915122986, 0.06797000020742416, 0.2876800000667572], [0.6021000146865845, 0.5497599840164185, 0.43869999051094055]]
4 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': 0.135, 'wheel_fr': 0.137, 'wheel_rl': 0.017, 'wheel_rr': 0.016} [[0.40738001465797424, 0.07320000231266022, 0.2878899872303009], [0.6137499809265137, 0.5559099912643433, 0.4383400082588196]]
5 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': 0.055, 'wheel_fr': 0.055, 'wheel_rl': 0.009, 'wheel_rr': 0.008} [[0.38795000314712524, 0.07720000296831131, 0.28885000944137573], [0.627810001373291, 0.5600799918174744, 0.4374299943447113]]
6 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': 0.095, 'wheel_fr': 0.095, 'wheel_rl': 0.077, 'wheel_rr': 0.076} [[0.374210000038147, 0.0870399996638298, 0.2888999879360199], [0.6376199722290039, 0.5551999807357788, 0.4359799921512604]]
7 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': 0.073, 'wheel_fr': 0.072, 'wheel_rl': 0.062, 'wheel_rr': 0.061} [[0.36667999625205994, 0.10189999639987946, 0.2894800007343292], [0.6445299983024597, 0.5405399799346924, 0.43408000469207764]]
8 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': 0.069, 'wheel_fr': 0.068, 'wheel_rl': -0.033, 'wheel_rr': -0.034} [[0.36487001180648804, 0.1252399981021881, 0.290800005197525], [0.6470199823379517, 0.5208899974822998, 0.4318099915981293]]
9 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': -0.077, 'wheel_fr': -0.079, 'wheel_rl': -0.049, 'wheel_rr': -0.049} [[0.361519992351532, 0.15625, 0.292820006608963], [0.6444600224494934, 0.4949899911880493, 0.42928001284599304]]
10 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': -0.091, 'wheel_fr': -0.092, 'wheel_rl': 0.017, 'wheel_rr': 0.017} [[0.3284899890422821, 0.13091999292373657, 0.29502999782562256], [0.6707500219345093, 0.47870001196861267, 0.42660000920295715]]
11 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': -0.149, 'wheel_fr': -0.149, 'wheel_rl': 0.007, 'wheel_rr': 0.007} [[0.35541000962257385, 0.15625, 0.2924399971961975], [0.6388700008392334, 0.4953399896621704, 0.4239000082015991]]
12 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': -0.166, 'wheel_fr': -0.166, 'wheel_rl': -0.079, 'wheel_rr': -0.078} [[0.3530299961566925, 0.12467999756336212, 0.29043999314308167], [0.6327900290489197, 0.5206800103187561, 0.4212999939918518]]
13 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': -0.304, 'wheel_fr': -0.303, 'wheel_rl': -0.08, 'wheel_rr': -0.079} [[0.35510000586509705, 0.10000000149011612, 0.289110004901886], [0.6305800080299377, 0.5411700010299683, 0.4227699935436249]]
14 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': -0.286, 'wheel_fr': -0.285, 'wheel_rl': 0.003, 'wheel_rr': 0.004} [[0.3607499897480011, 0.08405999839305878, 0.2885099947452545], [0.6232100129127502, 0.5550000071525574, 0.4245299994945526]]
15 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': -0.293, 'wheel_fr': -0.292, 'wheel_rl': 0.011, 'wheel_rr': 0.012} [[0.37136998772621155, 0.07738000154495239, 0.28867000341415405], [0.6097800135612488, 0.5597000122070312, 0.4261299967765808]]
16 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': -0.246, 'wheel_fr': -0.244, 'wheel_rl': -0.057, 'wheel_rr': -0.056} [[0.38624998927116394, 0.07309000194072723, 0.2882699966430664], [0.5907700061798096, 0.5554900169372559, 0.4271399974822998]]
17 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': -0.311, 'wheel_fr': -0.309, 'wheel_rl': -0.042, 'wheel_rr': -0.041} [[0.39770999550819397, 0.06817000359296799, 0.28780999779701233], [0.5675600171089172, 0.5501999855041504, 0.4275200068950653]]
18 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': -0.22, 'wheel_fr': -0.218, 'wheel_rl': 0.053, 'wheel_rr': 0.053} [[0.38822999596595764, 0.06345000118017197, 0.288100004196167], [0.5731800198554993, 0.5442100167274475, 0.4272899925708771]]
19 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': -0.161, 'wheel_fr': -0.158, 'wheel_rl': 0.068, 'wheel_rr': 0.068} [[0.3731499910354614, 0.0594400018453598, 0.28887999057769775], [0.5949100255966187, 0.5382300019264221, 0.42642998695373535]]
20 {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0} {'wheel_fl': -0.06, 'wheel_fr': -0.057, 'wheel_rl': 0.002, 'wheel_rr': 0.002} [[0.36267000436782837, 0.060189999639987946, 0.28902000188827515], [0.6127099990844727, 0.5364400148391724, 0.4249599874019623]]
max contacts {'front_flap': 0, 'drs_flap': 0, 'steering_wheel': 0, 'wheel_fl': 0, 'wheel_fr': 0, 'wheel_rl': 0, 'wheel_rr': 0}
range -0.311 0.137
joint contact triangle pairs [24 18] [44 44]
PASS 21 mechanical positions, 4 contact patches, joint contact, driver camera
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
~~~


# AMR26-14 · 游戏接入复测

2026-12-26 UTC · Codex · 本地执行 · 见 ../game/README.md

## game/checks/pack.log

~~~text
{
  nodes: 201,
  meshes: 181,
  materials: 71,
  maps: 28,
  triangles: [ 99789, 214375, 438500 ],
  raw: 24783032,
  gzip: 17343878,
  file: 23125307
}
~~~

## game/checks/physics.log

~~~text
Circuit/source D:\iscas2025\code\Not-F1\index.html track 3134.008454209718 m, 120 Hz
GLB, tyres, service, rounded collision box OK 3.398967 0.75685 0.3542
Previous chassis and 15s of driving identical mp421,w11,rb20,x01,w17,mac26,w14,sf26,rb22,r26,r26-27,e20
17° lock both sides, shift, brake OK 348.98 kW, 7.5s speed 233.3 km/h, regen 0.196 MJ
amr26 assist 59.73 km/h, manual 55.36 km/h, pass 54.99 km/h — stop, timing, reverse, recovery, takeover and walls OK
Pro laps 69.248, 67.222, 67.547, 67.546, 67.547, 67.546, 67.547, 67.547, 67.545, 67.547, 67.545, 67.547 peak 291.4 km/h gears 1,2,3,4,5,6,7,8 impact 0 [ 'road' ] active seconds 113.3
Solo 69.248 [ 'vale-dourado.1997.3134.v2.amr26' ] separate from mp421,w11,rb20,x01,w17,mac26,w14,sf26,rb22,r26,r26-27
Keyboard GP [ 'ready', 'formation', 'lights', 'race' ] results amr26 72.590, sf26 79.864, r26-27 80.478, w17 81.353, amr26 82.761
Spectator [ 'ready', 'formation', 'lights', 'race' ] results r26-27 80.302, sf26 82.001, amr26 82.723, amr26 84.114, w17 84.668
PASS
~~~

## game/checks/stage.log

~~~text
D:\iscas2025\code\Not-F1\AMR26\work\game-preview.html 286874898 bytes, preserved 9 blocks 285230236 bytes
SHA256 d7b626aa65cc7ab8df2803476fb5051832c64626ba4125876f522e642f2be18c
~~~

## game/checks/first.log

~~~text
open amr26-cockpit 30228 ms [ 'aston_martin_amr26_14.js' ]
eyes {"model":"amr26","loaded":true,"view":1,"started":false,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":0,"wing":0,"flap":0,"links":[0],"speed":0,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":0,"suspension":[0,0],"gear":1,"rpm":3862.5473005353933,"display":{"speed":0,"rpm":3863,"aero":0,"gear":"N","lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":76,"mirrors":[[0,[0,0,0],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[0,[0,0,0],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":3,"quality":0,"lod":2,"calls":1,"tri":2,"gl":0,"lost":false}
lcd {"model":"amr26","loaded":true,"view":1,"started":false,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":0,"wing":0,"flap":0,"links":[0],"speed":0,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":0,"suspension":[0,0],"gear":1,"rpm":3874.683251418531,"display":{"speed":0,"rpm":3873,"aero":0,"gear":"N","lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":39.32150413407421,"mirrors":[[0,[0,0,0],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[0,[0,0,0],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":136,"quality":0,"lod":2,"calls":1,"tri":2,"gl":0,"lost":false}
glove {"model":"amr26","loaded":true,"view":1,"started":false,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":0,"wing":0,"flap":0,"links":[0],"speed":0,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":0,"suspension":[0,0],"gear":1,"rpm":3768.9559976341543,"display":{"speed":0,"rpm":3770,"aero":0,"gear":"N","lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":23.048791478258458,"mirrors":[[0,[0,0,0],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[0,[0,0,0],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":207,"quality":0,"lod":2,"calls":1,"tri":2,"gl":0,"lost":false}
warning THREE.WebGLProgram: Program Info Log: (67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying it
inspect {"model":"amr26","loaded":true,"view":1,"started":false,"paused":false,"inspect":true,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":0,"wing":0,"flap":0,"links":[0],"speed":0,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":0,"suspension":[0,0],"gear":1,"rpm":3827.6697113437926,"display":{"speed":0,"rpm":3828,"aero":0,"gear":"N","lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":36.29999999999999,"mirrors":[[0,[0,0,0],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[0,[0,0,0],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":265,"quality":2,"lod":2,"calls":1,"tri":2,"gl":0,"lost":false}
studio {"model":"amr26","loaded":true,"view":1,"started":false,"paused":false,"inspect":true,"studio":true,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":0,"wing":0,"flap":0,"links":[0],"speed":0,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":0,"suspension":[0,0],"gear":1,"rpm":3799.748289921023,"display":{"speed":0,"rpm":3795,"aero":0,"gear":"N","lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":36.29999999999999,"mirrors":[[0,[0,0,0],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[0,[0,0,0],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":343,"quality":2,"lod":2,"calls":1,"tri":2,"gl":0,"lost":false}
wing {"model":"amr26","loaded":true,"view":1,"started":false,"paused":false,"inspect":true,"studio":true,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":1,"wing":-0.25,"flap":-0.15,"links":[1],"speed":0,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":0,"suspension":[0,0],"gear":1,"rpm":3757.0957541925295,"display":{"speed":0,"rpm":3759,"aero":100,"gear":"N","lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":13.97,"mirrors":[[0,[0,0,0],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[0,[0,0,0],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":483,"quality":2,"lod":2,"calls":1,"tri":2,"gl":0,"lost":false}
tail {"model":"amr26","loaded":true,"view":1,"started":false,"paused":false,"inspect":true,"studio":true,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":1,"wing":-0.25,"flap":-0.15,"links":[1],"speed":0,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":0,"suspension":[0,0],"gear":1,"rpm":3841.054194804957,"display":{"speed":0,"rpm":3832,"aero":100,"gear":"N","lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":13.119999999999997,"mirrors":[[0,[0,0,0],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[0,[0,0,0],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":583,"quality":2,"lod":2,"calls":1,"tri":2,"gl":0,"lost":false}
wheel {"model":"amr26","loaded":true,"view":1,"started":false,"paused":false,"inspect":true,"studio":true,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":0,"wing":0,"flap":0,"links":[0],"speed":0,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":0,"suspension":[0,0],"gear":1,"rpm":3823.359674720578,"display":{"speed":0,"rpm":3824,"aero":0,"gear":"N","lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":9.99,"mirrors":[[0,[0,0,0],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[0,[0,0,0],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":662,"quality":2,"lod":2,"calls":1,"tri":2,"gl":0,"lost":false}
left {"model":"amr26","loaded":true,"view":1,"started":false,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":0,"wing":0,"flap":0,"links":[0],"speed":0,"power":0,"steer":-0.2932264042248414,"rack":-2.1346689689636356,"fl":0.3099761299126277,"fr":0.27647667853705515,"spin":0,"suspension":[0.9882726708164978,0],"gear":1,"rpm":3873.5064050764563,"display":{"speed":0,"rpm":3874,"aero":0,"gear":"N","lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":76,"mirrors":[[0,[0,0,0],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[0,[0,0,0],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":750,"quality":0,"lod":2,"calls":1,"tri":2,"gl":0,"lost":false}
right {"model":"amr26","loaded":true,"view":1,"started":false,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":0,"wing":0,"flap":0,"links":[0],"speed":0,"power":0,"steer":0.2934673700016012,"rack":2.136423183996184,"fl":-0.2766901040310321,"fr":-0.31024463597217034,"spin":0,"suspension":[0,0.9890848074056406],"gear":1,"rpm":3816.717817080503,"display":{"speed":0,"rpm":3818,"aero":0,"gear":"N","lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":76,"mirrors":[[0,[0,0,0],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[0,[0,0,0],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":860,"quality":0,"lod":2,"calls":1,"tri":2,"gl":0,"lost":false}
straight {"model":"amr26","loaded":true,"view":1,"started":true,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":104.20000000000414,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":88.149300648176,"aero":1,"wing":-0.25,"flap":-0.15,"links":[1],"speed":156.08606700653695,"power":162.28238187410764,"steer":0,"rack":0,"fl":0,"fr":0,"spin":5.417171540751148,"suspension":[0,0],"gear":3,"rpm":12493.342772932638,"display":{"speed":156,"rpm":12493,"aero":100,"gear":3,"lit":15,"soc":93,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":78.14294408725449,"mirrors":[[16,[-0.26620758951531387,0.018990489368018337,0.9637286343146648],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[15,[0.26587309745776955,0.019724783199865665,0.9638062196188242],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":1297,"quality":0,"lod":1,"calls":1,"tri":2,"gl":0,"lost":false}
brake {"model":"amr26","loaded":true,"view":1,"started":true,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":104.88333333333802,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":115.89919232132888,"aero":0,"wing":0,"flap":0,"links":[0],"speed":123.39335820130005,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":1.927093353458021,"suspension":[0,0],"gear":4,"rpm":8476.68239950963,"display":{"speed":123,"rpm":8477,"aero":0,"gear":4,"lit":0,"soc":95,"brake":100,"lap":1,"delta":"--.---","mode":"REGEN","panelCount":1,"diodes":15,"flags":6},"fov":77.69409782971134,"mirrors":[[17,[-0.26778255790762784,0.02029469294367932,0.96326560569698],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[17,[0.27145450655837744,0.02118108562556054,0.9622181730152837],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":1342,"quality":0,"lod":1,"calls":1,"tri":2,"gl":0,"lost":false}
w11 {"model":"w11","view":1,"started":false,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":0,"speed":0,"power":0,"steer":0,"gear":1,"rpm":3738.210315194906,"fov":71,"frame":1396,"quality":0,"calls":1,"tri":2,"gl":0,"lost":false}
PASS drive
~~~

## game/checks/eyes.log

~~~text
open amr26-cockpit 28258 ms [ 'aston_martin_amr26_14.js' ]
mirror-q {"model":"amr26","loaded":true,"view":1,"started":false,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":0,"wing":0,"flap":0,"links":[0],"speed":0,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":0,"suspension":[0,0],"gear":1,"rpm":3769.710568254429,"display":{"speed":0,"rpm":3770,"aero":0,"gear":"N","lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":76,"mirrors":[[28,[-0.3527768595626657,0.02568106897999725,0.9353549968077083],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[0,[0,0,0],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":134,"quality":0,"lod":2,"calls":1,"tri":2,"gl":0,"lost":false}
mirror-e {"model":"amr26","loaded":true,"view":1,"started":false,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":0,"wing":0,"flap":0,"links":[0],"speed":0,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":0,"suspension":[0,0],"gear":1,"rpm":3826.646358655976,"display":{"speed":0,"rpm":3850,"aero":0,"gear":"N","lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":76,"mirrors":[[56,[-0.2700594605676837,0.024384257761369342,0.9625348283211985],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[29,[0.3527773879580669,0.02537029728883542,0.9353632783902522],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":373,"quality":0,"lod":2,"calls":1,"tri":2,"gl":0,"lost":false}
wide {"model":"amr26","loaded":true,"view":1,"started":true,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3113.448454209717,"aero":0,"wing":0,"flap":0,"links":[0],"speed":0,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":0,"suspension":[0,0],"gear":1,"rpm":3800,"display":{"speed":0,"rpm":3800,"aero":0,"gear":1,"lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":108,"mirrors":[[61,[-0.27067963529506467,0.024323340957483487,0.9623621512306044],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[47,[0.27067958257532065,0.024239898357664807,0.9623642714193317],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":476,"quality":0,"lod":1,"calls":1,"tri":2,"gl":0,"lost":false}
PASS eyes
~~~

## game/checks/change.log

~~~text
open r26-27 28044 ms [ 'audi_r26_27.js' ]
grid {"model":"amr26","loaded":true,"view":0,"started":false,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":0,"wing":0,"flap":0,"links":[0],"speed":0,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":0,"suspension":[0,0],"gear":1,"rpm":3811.5285960116294,"display":{"panelCount":1,"diodes":15,"flags":6},"fov":48.4,"mirrors":[[0,[0,0,0],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[0,[0,0,0],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":214,"quality":0,"lod":2,"calls":1,"tri":2,"gl":0,"lost":false}
cycle [
  [
    'w11',   'x01',
    'rb20',  'mp421',
    'w17',   'mac26',
    'w14',   'e20',
    'sf26',  'rb22',
    'r26',   'r26-27',
    'amr26'
  ],
  [
    'w11',   'rb20',
    'mp421', 'x01',
    'w17',   'mac26',
    'w14',   'e20',
    'sf26',  'rb22',
    'r26',   'r26-27',
    'amr26'
  ],
  'amr26'
]
PASS switch
~~~

## game/checks/pit.log

~~~text
open amr26-pit 33903 ms [ 'aston_martin_amr26_14.js' ]
change [{"tag":"FL","shift":1.0449392519757452,"rim":9,"hub":9,"carry":true,"tyres":9,"t":1.3083333333333311},{"tag":"FR","shift":1.1189633551832936,"rim":9,"hub":9,"carry":true,"tyres":9,"t":1.3083333333333311},{"tag":"RL","shift":0.9271596107349568,"rim":9,"hub":9,"carry":true,"tyres":9,"t":1.3083333333333311},{"tag":"RR","shift":0.9874620923744113,"rim":9,"hub":9,"carry":true,"tyres":9,"t":1.3083333333333311}]
service {"model":"amr26","loaded":true,"view":0,"started":true,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":true,"practice":{"practice":true,"request":true,"guiding":true,"lane":true,"limited":true,"service":1.7666666666666628,"stops":0,"done":false,"exitAge":117.91666666668172,"manual":false,"visit":true,"missed":false,"box":true,"from":null},"track":31.724181071359453,"aero":0,"wing":0,"flap":0,"links":[0],"speed":1.622984522657649e-130,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":5.189066609138973,"suspension":[0,0],"gear":1,"rpm":3791.534379130866,"display":{"panelCount":1,"diodes":15,"flags":6},"fov":48.4,"mirrors":[[0,[0,0,0],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[0,[0,0,0],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":1426,"quality":0,"lod":0,"calls":1,"tri":2,"gl":0,"lost":false}
merge {"model":"amr26","loaded":true,"view":0,"started":true,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":true,"practice":{"practice":true,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":1,"done":false,"exitAge":0.6083333333333336,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":203.86292436449503,"aero":0,"wing":0,"flap":0,"links":[0],"speed":102.91150567193804,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":1.1001056428039573,"suspension":[0,0],"gear":2,"rpm":10347.220720522673,"display":{"panelCount":1,"diodes":15,"flags":6},"fov":50.53577518156959,"mirrors":[[0,[0,0,0],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[0,[0,0,0],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":2732,"quality":1,"lod":1,"calls":1,"tri":2,"gl":0,"lost":false}
PASS pit
~~~

## game/checks/wide.log

~~~text
D:\iscas2025\code\Not-F1\AMR26\work\game-preview.html 286875052 bytes, preserved 9 blocks 285230236 bytes
SHA256 e7c789ff8711fa3b7869e4ce467515fb7de78aef07cd89258096ed07e76da7e8
open amr26-cockpit 28460 ms [ 'aston_martin_amr26_14.js' ]
mirror-q {"model":"amr26","loaded":true,"view":1,"started":false,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":0,"wing":0,"flap":0,"links":[0],"speed":0,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":0,"suspension":[0,0],"gear":1,"rpm":3876.7553372393268,"display":{"speed":0,"rpm":3877,"aero":0,"gear":"N","lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":76,"mirrors":[[28,[-0.3527766063464347,0.025731683745049555,0.9353537012629702],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[0,[0,0,0],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":122,"quality":0,"lod":2,"calls":1,"tri":2,"gl":0,"lost":false}
mirror-e {"model":"amr26","loaded":true,"view":1,"started":false,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":0,"wing":0,"flap":0,"links":[0],"speed":0,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":0,"suspension":[0,0],"gear":1,"rpm":3720.898079390076,"display":{"speed":0,"rpm":3728,"aero":0,"gear":"N","lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":76,"mirrors":[[41,[-0.27006085045354444,0.024304561575599848,0.9625364540311845],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[25,[0.3527762707351654,0.0257116222147706,0.9353543795210857],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":287,"quality":0,"lod":2,"calls":1,"tri":2,"gl":0,"lost":false}
wide {"model":"amr26","loaded":true,"view":1,"started":true,"paused":false,"inspect":false,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3113.448454209717,"aero":0,"wing":0,"flap":0,"links":[0],"speed":0,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":0,"suspension":[0,0],"gear":1,"rpm":3800,"display":{"speed":0,"rpm":3800,"aero":0,"gear":1,"lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":97.55159693185301,"mirrors":[[48,[-0.16212202827105704,0.02439670580707599,0.98646908146938],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[42,[0.16212145268971578,0.024155757756265724,0.9864751055880718],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":389,"quality":0,"lod":1,"calls":1,"tri":2,"gl":0,"lost":false}
mirror edges [ 0.9327503206958556, 0.9327503206958556 ]
PASS eyes
~~~

## game/checks/publish.log

~~~text
D:\iscas2025\code\Not-F1\index.html 286873767 bytes, preserved 9 blocks 285230236 bytes
SHA256 7364f69e821aa8fbc7aed774e132158a2fb38554eccda6c01079156b2bf05ffa
~~~

## game/checks/embedded.log

~~~text
Embedded D:\iscas2025\code\Not-F1\index.html track 3134.008454209718 m, 120 Hz
GLB, tyres, service, rounded collision box OK 3.398967 0.75685 0.3542
Previous chassis and 15s of driving identical mp421,w11,rb20,x01,w17,mac26,w14,sf26,rb22,r26,r26-27,e20
17° lock both sides, shift, brake OK 348.98 kW, 7.5s speed 233.3 km/h, regen 0.196 MJ
amr26 assist 59.73 km/h, manual 55.36 km/h, pass 54.99 km/h — stop, timing, reverse, recovery, takeover and walls OK
Pro laps 69.248, 67.222, 67.547, 67.546, 67.547, 67.546, 67.547, 67.547, 67.545, 67.547, 67.545, 67.547 peak 291.4 km/h gears 1,2,3,4,5,6,7,8 impact 0 [ 'road' ] active seconds 113.3
Solo 69.248 [ 'vale-dourado.1997.3134.v2.amr26' ] separate from mp421,w11,rb20,x01,w17,mac26,w14,sf26,rb22,r26,r26-27
Keyboard GP [ 'ready', 'formation', 'lights', 'race' ] results amr26 72.590, sf26 79.864, r26-27 80.478, w17 81.353, amr26 82.761
Spectator [ 'ready', 'formation', 'lights', 'race' ] results r26-27 80.302, sf26 82.001, amr26 82.723, amr26 84.114, w17 84.668
PASS
~~~

## game/checks/gp.log

~~~text
Garage/index.html #amr26 CHASE
Play/AMR26.html #amr26-cockpit FIRST PERSON
grid [ 'amr26', 'amr26' ]
formation 暖胎圈  ·  3134 m → 暖胎圈  ·  3133 m
free {"car":"w11","amr":false,"view":0,"paused":false,"ready":false,"rivals":[],"gl":0,"lost":false}
grid [ 'amr26', 'w11', 'rb20' ]
spectator {"car":"w11","amr":false,"view":2,"paused":false,"phase":"formation","spectator":true,"ready":false,"lineup":[["amr26",true,6],["w11",false,0],["rb20",false,0]],"rivals":[["GP · ALO",true,9],["GP · SEN",true,4]],"gl":0,"lost":false}
follow {"car":"amr26","amr":true,"view":2,"paused":false,"phase":"formation","spectator":true,"ready":true,"lineup":[["amr26",true,15],["w11",false,0],["rb20",false,0]],"rivals":[["GP · RAI",true,3],["GP · SEN",true,4]],"gl":0,"lost":false}
restored {"car":"w11","amr":false,"view":0,"paused":false,"ready":false,"rivals":[],"gl":0,"lost":false}
PASS
~~~

## game/checks/data.log

~~~text
节点、材质、采样器、纹理关联、顶点、UV、形变、完整三角面索引一致 201 71 28 669 [ 99789, 214375, 438500 ]
游戏 GLB 0 errors 0 warnings {
  UNUSED_MESH_TANGENT: 45,
  UNUSED_OBJECT: 290,
  IMAGE_NPOT_DIMENSIONS: 1
}
PASS
~~~

## game/checks/controls.log

~~~text
warning THREE.WebGLProgram: Program Info Log: (67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying it
open amr26-controls 29406 ms [ 'aston_martin_amr26_14.js' ]
amr26-controls {"model":"amr26","loaded":true,"view":0,"started":false,"paused":false,"inspect":true,"studio":false,"watch":false,"pit":false,"practice":{"practice":false,"request":false,"guiding":false,"lane":false,"limited":false,"service":0,"stops":0,"done":false,"exitAge":99,"manual":false,"visit":false,"missed":false,"box":true,"from":null},"track":3111.508454209717,"aero":0,"wing":0,"flap":0,"links":[0],"speed":0,"power":0,"steer":0,"rack":0,"fl":0,"fr":0,"spin":0,"suspension":[0,0],"gear":1,"rpm":3799.8559049355845,"display":{"speed":0,"rpm":3812,"aero":0,"gear":"N","lit":0,"soc":100,"brake":0,"lap":1,"delta":"--.---","mode":"ALO14","panelCount":1,"diodes":15,"flags":6},"fov":41.6,"mirrors":[[0,[0,0,0],[-0.5923033952713013,0.790199875831604,-0.4131990522146226]],[0,[0,0,0],[0.5923033952713013,0.790199875831604,-0.4131990522146224]]],"frame":31,"quality":2,"lod":2,"calls":1,"tri":2,"gl":0,"lost":false}
PASS amr26-controls
~~~

复核脚本初次把镜面和方向盘的多材质网格当作单个图元，已对两者完整保留所有图元。首次同步检查把 pitcrew 的局部 amr 短名误判成其他修改，核对差异后修正。数据自检初次未考虑稀疏访问器的隐式零值底层，改为逐一核对实际存在的底层、索引与增量后通过。第一次正赛广角截断镜壳外缘，修正后的投影见 wide.log。

正式页与最后一次验证页扣除相对路径与探针后逐字节相同，9 块大数据一致。重复安装转换无变化，git diff --check -- Garage Circuit Play 通过。工程和独立展厅原摘要保持不变。
