"""Codex 2026-12-26 · 仅本地运行的 glTF 单元、契约与交互冒烟检查。"""
import base64,csv,gzip,hashlib,json,re,unittest
from pathlib import Path
from io import BytesIO
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from inspect_asset import load

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
class AMR26(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc,view,read=load('AMR26.glb')
        cls.read=staticmethod(read)
        cls.view=staticmethod(view)
        cls.nodes={n['name']:n for n in cls.doc['nodes']}
        cls.mats={m['name']:m for m in cls.doc['materials']}
    def test_sources(self):
        for folder in ['Racecraft','original/Sketchfab']:
            directory=Path(folder)
            for line in (directory/'SHA256SUMS').read_text().splitlines():
                digest,name=line.strip().split(maxsplit=1)
                self.assertEqual(sha(directory/name),digest.lower())
        self.assertEqual(sha('work/base.glb'),sha('original/Sketchfab/source/f1_2026_amr26.glb'))
    def test_glb_geometry(self):
        self.assertEqual(self.doc['asset']['version'],'2.0')
        count=0
        for m in self.doc['meshes']:
            for p in m['primitives']:
                a=p['attributes']
                pos=self.read(a['POSITION'])
                norm=self.read(a['NORMAL'])
                self.assertTrue(np.isfinite(pos).all())
                self.assertTrue(np.allclose(np.linalg.norm(norm,axis=1),1,atol=.001))
                ids=self.read(p['indices'])
                self.assertGreater(len(ids),0)
                self.assertLess(ids.max(),len(pos))
                self.assertEqual(len(ids)%3,0)
                count+=len(ids)//3
                if 'TANGENT' in a:
                    t=self.read(a['TANGENT'])
                    self.assertTrue(np.allclose(np.linalg.norm(t[:,:3],axis=1),1,atol=.001))
                if 'TEXCOORD_0' in a:self.assertTrue(np.isfinite(self.read(a['TEXCOORD_0'])).all())
        self.assertEqual(count,438500)
        self.assertFalse('driver' in self.nodes or 'helmet' in self.nodes)
    def test_textures(self):
        for img in self.doc['images']:
            self.assertIn('bufferView',img)
            with Image.open(BytesIO(self.view(img['bufferView']))) as im:im.verify()
        for name in ['force_india_number_14','force_india_decals','force_india_sw_decals']:
            self.assertIn(self.mats[name]['alphaMode'],('BLEND','MASK'))
        m=self.mats['force_india_paint']
        self.assertGreater(m['extensions']['KHR_materials_clearcoat']['clearcoatFactor'],.6)
        self.assertIn('metallicRoughnessTexture',m['pbrMetallicRoughness'])
        def pixels(texture):
            image=self.doc['textures'][texture['index']]['source']
            return np.asarray(Image.open(BytesIO(self.view(self.doc['images'][image]['bufferView']))))
        coat=pixels(m['extensions']['KHR_materials_clearcoat']['clearcoatTexture'])[:,:,0]
        mr=pixels(m['pbrMetallicRoughness']['metallicRoughnessTexture'])
        for metal,rough,clear in [(169,61,189),(18,122,14),(9,84,58)]:
            mask=mr[:,:,2]==metal
            self.assertTrue(mask.any())
            self.assertTrue(np.all(mr[:,:,1][mask]==rough))
            self.assertTrue(np.all(coat[mask]==clear))
        self.assertEqual(m['normalTexture']['texCoord'],1)
        for i in [1,2,3]:
            name='force_india_carbon'+str(i)
            for mesh in self.doc['meshes']:
                for p in mesh['primitives']:
                    if self.doc['materials'][p['material']]['name']==name:
                        uv=self.read(p['attributes']['TEXCOORD_0'])
                        self.assertGreater(np.ptp(uv,axis=0).min(),.01)
        self.assertTrue({'LCD_14','mirror_L','mirror_R'}<=set(self.mats))
        self.assertTrue(all('LED_%02d'%i in self.mats for i in range(1,16)))
    def test_material_bindings(self):
        rows=[]
        images=self.doc['images']
        textures=self.doc['textures']
        def image_name(slot):
            if not slot:return ''
            tex=textures[slot['index']]
            return images[tex['source']]['name']
        for m in self.doc['materials']:
            pbr=m.get('pbrMetallicRoughness',{})
            coat=m.get('extensions',{}).get('KHR_materials_clearcoat',{})
            normal=m.get('normalTexture',{})
            color=pbr.get('baseColorTexture')
            slots=[color,normal,pbr.get('metallicRoughnessTexture'),coat.get('clearcoatTexture'),m.get('emissiveTexture')]
            maps=[image_name(slot) for slot in slots]
            if m['name']=='force_india_paint':
                self.assertEqual(maps[:4],['Silverstone','Mica','Lacquer','Lacquer'])
                self.assertAlmostEqual(coat['clearcoatRoughnessFactor'],.085,places=5)
            if m['name']=='force_india_color':
                self.assertEqual(maps[0],'driver_color.dds')
                image=images[textures[color['index']]['source']]
                with Image.open(BytesIO(self.view(image['bufferView']))) as swatch:
                    self.assertEqual(swatch.size,(64,64))
                    self.assertEqual(len(swatch.convert('RGB').getcolors(2)),1)
            if m['name']=='LCD_14':self.assertEqual(maps[0],maps[-1])
            values=[pbr.get('metallicFactor',1.),pbr.get('roughnessFactor',1.),
                    coat.get('clearcoatFactor',0.),coat.get('clearcoatRoughnessFactor',0.)]
            self.assertTrue(all(0<=v<=1 for v in values))
            rows.append([m['name'],m.get('extras',{}).get('map_source',''),*maps,
                         normal.get('texCoord',0) if normal else '',m.get('alphaMode','OPAQUE'),
                         *[round(v,5) for v in values]])
        for i in range(len(images)):
            self.assertEqual(len({t.get('sampler') for t in textures if t['source']==i}),1)
        self.assertEqual(len(rows),71)
        with Path('checks/materials.csv').open('w',encoding='utf-8-sig',newline='') as handle:
            writer=csv.writer(handle)
            writer.writerow(['材质','原图名称','底色','法线','粗糙度G与金属度B','清漆R','自发光','法线UV序号','透明模式',
                             '金属度因子','粗糙度因子','清漆权重因子','清漆粗糙度因子'])
            writer.writerows(rows)
    def test_rig(self):
        for side in ('l','r'):
            steer=self.nodes['steer_f'+side]
            self.assertTrue({'upright_f'+side,'camber_f'+side}<={self.doc['nodes'][i]['name'] for i in steer['children']})
            self.assertIn('wheel_f'+side,[self.doc['nodes'][i]['name'] for i in self.nodes['camber_f'+side]['children']])
        for name,pivot in [('drs_flap',[0,.966,-2.521]),('front_flap',[0,.227,2.189]),('steering_wheel',[0,.62496,.45])]:
            self.assertTrue(np.allclose(self.nodes[name]['translation'],pivot,atol=1e-5))
        changed=[m['extras']['targetNames'] for m in self.doc['meshes'] if 'targets' in m['primitives'][0]]
        self.assertEqual(changed.count(['Travel']),2)
        self.assertIn(['Left','Right'],changed)
    def test_node_tree(self):
        # 直接遍历交付 GLB 的场景树。变换均为 glTF 米制坐标，四元数次序 XYZW。
        seen=set()
        records=[]
        nodes=self.doc['nodes']
        observed={}
        def visit(i,parent,path):
            self.assertNotIn(i,seen)
            seen.add(i)
            node=nodes[i]
            name=node['name']
            local=np.eye(4)
            if 'matrix' in node:
                local=np.array(node['matrix']).reshape(4,4).T
            else:
                rotation=Rotation.from_quat(node.get('rotation',[0,0,0,1]))
                local[:3,:3]=rotation.as_matrix()@np.diag(node.get('scale',[1,1,1]))
                local[:3,3]=node.get('translation',[0,0,0])
            global_m=parent@local
            observed[name]=global_m[:3,3]
            self.assertTrue(np.isfinite(global_m).all())
            self.assertAlmostEqual(np.linalg.det(global_m[:3,:3]),1.,places=5)
            mesh=self.doc['meshes'][node['mesh']] if 'mesh' in node else {}
            prims=mesh.get('primitives',[])
            faces=sum(self.doc['accessors'][p['indices']]['count']//3 for p in prims)
            mats=' / '.join(self.doc['materials'][p['material']]['name'] for p in prims)
            targets=' / '.join(mesh.get('extras',{}).get('targetNames',[]))
            role=node.get('extras',{}).get('wheel_role','')
            quat=Rotation.from_matrix(local[:3,:3]).as_quat()
            records.append([i,name,path[-1] if path else '',mats,faces,role,targets,
                *local[:3,3].round(8),*quat.round(8),*global_m[:3,3].round(8),'/'.join(path+[name])])
            for child in node.get('children',[]):visit(child,global_m,path+[name])
        for i in self.doc['scenes'][self.doc['scene']]['nodes']:visit(i,np.eye(4),[])
        self.assertEqual(len(seen),len(nodes))
        self.assertEqual(len(observed),len(nodes))
        self.assertEqual(sum(r[4] for r in records),438500)
        blender=json.loads(Path('checks/blend.json').read_text(encoding='utf8'))
        for name,(x,y,z) in blender['pivots'].items():
            np.testing.assert_allclose(observed[name],[x,z,-y],atol=1e-6)
        with Path('checks/nodes.csv').open('w',encoding='utf-8-sig',newline='') as handle:
            writer=csv.writer(handle)
            writer.writerow(['序号','节点','父级','材质','三角面','轮组拆装','形变目标','局部X_m','局部Y_m','局部Z_m',
                             '旋转X','旋转Y','旋转Z','旋转W','世界X_m','世界Y_m','世界Z_m','装配路径'])
            writer.writerows(records)
    def test_roundtrip(self):
        raw,glb=[json.loads(Path('checks/'+p+'.json').read_text()) for p in ['blend','glb']]
        for k in ['triangles','objects','poses','pivots','radii']:self.assertEqual(raw[k],glb[k])
        self.assertTrue(np.allclose(raw['bbox'],glb['bbox'],atol=.000001))
        self.assertLess(abs(glb['wheelbase']-3.399),.0001)
        issues=json.loads(Path('checks/validator.json').read_text())['issues']
        self.assertEqual((issues['numErrors'],issues['numWarnings']),(0,0))
    def test_evaluated_positions(self):
        # UV 缝和锐边使导入后的顶点数变化，按装配组双向匹配空间位置。
        rows=[]
        for i in range(5):
            with np.load(f'work/blend-pose{i}.npz') as a, np.load(f'work/glb-pose{i}.npz') as b:
                self.assertEqual(set(a.files),set(b.files))
                self.assertTrue({'suspension','front_linkage','rear_linkage','steering_wheel'}<=set(a.files))
                for k in sorted(a.files):
                    v,w=a[k],b[k]
                    d0=cKDTree(w).query(v)[0].max()
                    d1=cKDTree(v).query(w)[0].max()
                    rows.append([i,k,len(v),len(w),round(d0*1e6,6),round(d1*1e6,6)])
        output='pose,group,blend_vertices,glb_vertices,to_glb_um,to_blend_um\n'
        output+=''.join(','.join(map(str,row))+'\n' for row in rows)
        Path('checks/pose-distance.csv').write_text(output,encoding='utf8')
        worst=max(rows,key=lambda r:max(r[-2:]))
        self.assertLess(max(worst[-2:]),2.0,worst)
    def test_service(self):
        for corner in ('fl','fr','rl','rr'):
            parts=[self.doc['nodes'][i] for i in self.nodes['wheel_'+corner]['children']]
            self.assertTrue(any('Spindle_core' in p['name'] for p in parts))
            for p in parts:
                kept=any(x in p['name'] for x in ('Spindle','BrakeBell','RotorVanes','discs'))
                self.assertEqual(p['extras']['wheel_role'],'hub' if kept else 'rim_tyre')
        for name in ('body','front_flap','drs_flap'):
            names=[self.doc['nodes'][i]['name'] for i in self.nodes[name]['children']]
            self.assertTrue(any('Clevis' in n for n in names))
    def test_travel(self):
        sweep=json.loads(Path('checks/sweep.json').read_text())
        self.assertEqual(len(sweep),21)
        for i,s in enumerate(sweep):
            self.assertAlmostEqual(s['Aero'],i/20)
            self.assertEqual(len(s['hits']),7)
            self.assertFalse(any(s['hits'].values()))
            self.assertGreater(min(s['joint']),0)
            self.assertLess(max(map(abs,s['ground_mm'].values())),.5)
            self.assertGreater(min(s['eye_bounds'][0]),0.)
            self.assertLess(max(s['eye_bounds'][1][:2]),1.)
    def test_cameras(self):
        # 使用记录的相机矩阵独立重投影，避免把镜头参数误差当成模型误差。
        outside=json.loads(Path('reference/camera.json').read_text(encoding='utf8'))
        onboard=json.loads(Path('reference/onboard.json').read_text(encoding='utf8'))
        rays=json.loads(Path('checks/tcam-rays.json').read_text(encoding='utf8'))
        limits={'shanghai0':3.2,'shanghai1':7.1,'shanghai2':9.5,'team3':3.1,'Onboard':12.1,'Lens':19.5}
        self.assertEqual(set(outside)|set(onboard),set(limits))
        lines=['camera,width,height,points,median_error_px,max_error_px,max_reproduction_error_px']
        for name,entry in (outside|onboard).items():
            if name in outside:
                w,h=(950,534) if name.startswith('shanghai') else (1440,600)
                pts=np.array(entry['landmark_model_m'])
                ref=np.array(entry['landmark_observed_px'])
                fit=np.array(entry['landmark_fit_px'])
            else:
                w,h=1350,759
                pts=np.array([x['point_m'] for x in rays])
                ref=np.array(entry['observed_px'])
                fit=np.array(entry['projected_px'])
            mat=np.array(entry['matrix_world'])
            R=mat[:3,:3]
            self.assertTrue(np.allclose(R.T@R,np.eye(3),atol=1e-6))
            self.assertAlmostEqual(np.linalg.det(R),1.,places=6)
            local=(pts-mat[:3,3])@R
            self.assertTrue((local[:,2]<0).all())
            focal=w*entry['lens']/entry['sensor_width']
            pixels=local[:,:2]*[-focal,focal]/local[:,2:]+[w/2,h/2]
            residual=np.linalg.norm(pixels-ref,axis=1)
            drift=np.max(np.abs(pixels-fit))
            self.assertLess(drift,.06,name)
            self.assertLess(np.median(residual),limits[name],name)
            lines.append(f'{name},{w},{h},{len(pts)},{np.median(residual):.4f},{residual.max():.4f},{drift:.5f}')
        Path('checks/calibration.csv').write_text('\n'.join(lines)+'\n',encoding='utf8')
    def test_offline(self):
        html=Path('index.html').read_bytes()
        data=max(re.findall(rb'[A-Za-z0-9+/=]{1024,}',html),key=len)
        self.assertEqual(gzip.decompress(base64.b64decode(data)),Path('AMR26.glb').read_bytes())
        hdr=html.split(b'id="outdoor">')[1].split(b'</script>')[0]
        self.assertEqual(base64.b64decode(hdr),Path('reference/airfield.hdr').read_bytes())
        log=[json.loads(x) for x in Path('viewer/checks/offline.log').read_text(encoding='utf8').splitlines()]
        self.assertIn({'sha256':sha('AMR26.glb')},log)
        mirrors=next(r['outdoor'] for r in log if 'outdoor' in r)
        self.assertEqual(len({m['hash'] for m in mirrors}),2)
        self.assertTrue(all(m['colors']>100 and m['ray'][2]<-.9 for m in mirrors))
        self.assertEqual(log[-1]['status'],'PASS')
if __name__=='__main__':unittest.main(verbosity=2)
