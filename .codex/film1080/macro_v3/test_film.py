# 2026-12-26 Codex。单元、运动学与实拍结果检查。所有验证仅在本机执行。
import sys,unittest,json
from race import *
from validate_motion import *
from spray import state,fade,liquid_mesh,init_spray,droplets,puddle,wake
class Choreography(unittest.TestCase):
    def test_ignite(self):
        a=[ignition(f) for f in range(120)]
        self.assertEqual(sorted(set(k for k,_,_,_ in a)),list(range(40)))
        self.assertTrue(all(0<=n<=15 for _,_,_,n in a))
        self.assertEqual([a[j][3] for j in [0,60,85,119]],[0.,15.,0.,0.])
        self.assertEqual(a[0][1:3],(0,'N'))
        self.assertTrue(all(g==('N' if f<87 else '1') for f,(_,_,g,_) in enumerate(a)))
        self.assertTrue(3700<=a[76][1]<=3900 and 4300<a[-1][1]<5000)
        self.assertEqual(ignition(-2),a[0])
        self.assertEqual(ignition(121),a[-1])
        from PIL import Image
        with Image.open(D/'models/starter.png') as atlas:
            self.assertEqual(atlas.size,(8192,2640))
            atlas.verify()
    def test_slots(self):
        self.assertEqual(len(set(ids)),12)
        self.assertEqual(sorted(rank),list(range(12)))
        self.assertTrue(all(abs(launch(i,17.99)[0]-slot(i)[0])<1e-6 for i in range(12)))
        self.assertEqual([round(47+min(range(648),key=lambda j:abs(rise(i,j/48)[0]-132))/48,3) for i in (0,6,10)],[53.,53.604,53.875])
        self.assertLess(max(launch(i,18.02)[0]-slot(i)[0] for i in range(12)),.001)
        self.assertGreater(min(launch(i,18.7)[0]-slot(i)[0] for i in range(12)),.9)
    def test_distance(self):
        for tag in routes:
            if len(cars_for[tag])>1:self.assertFalse(gaptest(routes[tag],0,duration[tag],3,cars_for[tag]))
        for tag,fn,n in [('fly',rise,13.5),('start',launch,23)]:self.assertFalse(gaptest(fn,0,n,3))
    def test_timing(self):
        self.assertEqual(sum(duration.values()),23)
        for i in cars_for['onboard']:
            np.testing.assert_allclose(onboard(i,0),launch(i,23),atol=.00001)
        for i in (0,4):np.testing.assert_allclose(mirror(i,4),win(i,0),atol=.00001)
        self.assertTrue(3134.008<win(0,3.85)[0] and 3134.008>win(4,3.85)[0])
    def test_slow(self):
        t=np.arange(0,5,1/(48*4));times=np.asarray([film_time(j) for j in t])
        v=np.gradient(times,t)
        np.testing.assert_allclose(v,.05,rtol=0,atol=1e-11)
        self.assertAlmostEqual(state(88)[1],40.)
        self.assertAlmostEqual(state(102)[2]-state(66)[2],41*.0375)
        self.assertAlmostEqual((3.6/41)/.05,1.7561,places=3)
        self.assertTrue(0<state(66)[2]<.3 and 0<state(150)[2]-3.6<.3)
        self.assertLess(abs(mirror(0,31/fps)[0]+1.55-2864.21),.5)
    def test_tripod(self):
        from mist import grid,norm
        for tag in ['macro_water','water']:
            path=D/(tag+'-motion.npz')
            if not path.exists():continue
            data=np.load(path)
            view=data['views'][2:-2]
            self.assertEqual(view.shape,(240,9))
            # 足足 240 帧，位置、四元数、焦距和对焦距离均不能改变。
            np.testing.assert_array_equal(view,np.broadcast_to(view[0],view.shape))
            self.assertAlmostEqual(view[0,7],50.6,places=4)
            projected=[]
            for offset,across in [(1.90,0.),(-1.7,-.0475)]:
                y=data['cars'][0,2:-2,1]+offset
                l,c,r=grid(y).transpose(1,0,2)
                ahead=norm(grid(y+1.62)[:,1]-grid(y-1.62)[:,1])
                normal=norm(np.cross(r-l,ahead))
                pos=c+norm(np.cross(ahead,normal))*(tire_x+across)+normal*.355
                box=project(np.stack((pos-.355*normal,pos,pos+.355*normal),1),view)
                xy=box[:,1,:2]
                self.assertTrue(np.all(np.diff(xy[:,0])>0))
                middle=np.argmin(abs(xy[:,0]-960))
                # 特写构图应能看到接地处和前景水花，轮胎顶端自然超出画幅。
                self.assertTrue(590<box[middle,0,1]<690 and box[middle,2,1]<0)
                self.assertGreater(box[middle,0,1]-box[middle,2,1],804)
                projected.append(xy)
            front,rear=projected
            self.assertEqual([int(np.argmin(abs(p[:,0]-960))) for p in projected],[69,153])
            # 后轮中心比前轮内缩 4.75 厘米，透视差控制在画幅宽度的 0.6% 内。
            self.assertLess(np.linalg.norm(front[61]-rear[145]),1920*.006)
            self.assertTrue(np.all((front[90:126,0]>1920)&(rear[90:126,0]<0)))
            self.assertLess(front[0,0],0)
            self.assertGreater(rear[-1,0],1920)
    def test_spray(self):
        src=init_spray(False)
        a=state(49)[0]
        self.assertEqual(len(droplets(a,src)[0]),0)
        a=state(174)[0]
        x,r,v=droplets(a,src)
        self.assertGreater(len(x),1200)
        self.assertTrue(np.isfinite(x).all() and np.isfinite(v).all())
        self.assertGreater(x[:,2].max(),.22)
        self.assertTrue(np.all(r>.0) and np.all(r<.0055))
        self.assertIsNone(liquid_mesh(239))
        v,tr=puddle()
        self.assertTrue(tr.max()<len(v) and tr.min()>=0)
        self.assertGreater(v[:,2].max(),.003)
        self.assertLess(v[:,2].min(),-.003)
        self.assertLess(abs(v[:,2]).max(),.011)
        np.testing.assert_allclose(wake(v,-.9),v,atol=1e-7)
        ripples=wake(v,3.54)
        patch=(abs(v[:,0])<.075)&(v[:,1]>1)&(v[:,1]<3.25)
        self.assertLess(np.median(ripples[patch,2]),0)
        self.assertLess(abs(ripples[:,2]).max(),.017)
    def test_wet_ground(self):
        wet=np.load(D/'wet.npy',mmap_mode='r')
        self.assertEqual(wet.shape,(49152,512))
        for y,x in [(901.52,tire_x),(2867,-4.1755)]:
            j=int(y/3134.008*len(wet));i=round((x+6.6)*512/23)
            self.assertLess(wet[j,i],.32)
    def test_shallow_pools(self):
        from trackmist import pools,ripple,axles
        src=pools()
        self.assertGreater(len(src),50000)
        self.assertTrue(np.isfinite(src).all() and (np.diff(src[:,0])>=0).all())
        self.assertTrue(src[:,0].min()>400/fps and src[:,0].max()>647/fps)
        # 每个出水点必须处于对应轮胎的胎宽内，左右两边独立验证。
        st=leader(400/fps)+56*(src[:,0]-400/fps)
        side=np.zeros(len(src),np.int8)
        for axle in axles():
            for i,(width,offset) in enumerate(axle):
                match=abs(st-lag[i]+offset-src[:,2])<1e-4
                for sign in [-1,1]:
                    side[match&(abs(src[:,1]-xs[i]-sign*width)<.1551)]=sign
        self.assertTrue((side!=0).all())
        self.assertGreater(min((side>0).sum(),(side<0).sum()),10000)
        canvas=np.zeros((804,1920,3),np.float32)
        self.assertIsNone(ripple(canvas,None,399))
        self.assertIsNone(ripple(canvas,None,648))
        self.assertIsNone(ripple(canvas,np.zeros((804,1920)),556))
        self.assertFalse(canvas.any())
        count,peak,avg=ripple(canvas,None,556)
        self.assertGreater(count,2000)
        self.assertTrue(.02<peak<.5 and 0<avg<.02)
        self.assertTrue(np.isfinite(canvas).all() and canvas.max()>.01)
        ripple(canvas,None,647)
        for tag,n in [('onboard',48),('battle',140)]:
            self.assertIsNone(ripple(canvas,np.zeros((804,1920)),n,tag=tag))
            count,peak,avg=ripple(canvas,None,n,tag=tag)
            self.assertTrue(count>50 and .02<peak<.5 and 0<avg<.02)
    def test_pack_on_screen(self):
        surf=np.load(R/'Pursuit/assets/surface.npy').astype('f8')
        def xyz(s):
            t=s*len(surf)/3134.008;j=np.floor(t).astype(int);u=(t-j)[:,None,None]
            return surf[j%len(surf)]*(1-u)+surf[(j+1)%len(surf)]*u
        def unit(x):return x/np.linalg.norm(x,axis=1)[:,None]
        sizes=np.array(footprints())
        for tag,lo,hi in [('fly',460,648),('start',0,160)]:
            data=np.load(D/(tag+'-motion.npz'))
            cars=data['cars'][:,lo+2:hi+2,:].transpose(1,0,2)
            views=data['views'][lo+2:hi+2]
            s=cars[:,:,1].ravel()
            w,l,shift=np.tile(sizes,(len(views),1)).T
            left,c,right=xyz(s).transpose(1,0,2)
            fwd=unit(xyz(s+1.62)[:,1]-xyz(s-1.62)[:,1])
            z=unit(np.cross(right-left,fwd));across=unit(np.cross(fwd,z))
            pos=c+across*cars[:,:,2].reshape(-1,1)
            points=np.stack([pos+across*(w*a)[:,None]+fwd*(shift+l*b)[:,None]+z*h
                            for a in [-.5,.5] for b in [-.5,.5] for h in [0.,1.09]],1)
            xy=project(points,np.repeat(views,12,0))
            good=(xy[...,0]>0)&(xy[...,0]<1920)&(xy[...,1]>0)&(xy[...,1]<804)&(xy[...,2]>0)
            self.assertTrue(good.all(),tag)
    @unittest.skipUnless((D/'fluid/poolC/cache/mesh/fluid_mesh_0126.bobj.gz').exists(),'等待第 126 帧液面网格')
    def test_fluid_sequence(self):
        from liquid import flip
        highs=[]
        for i in range(1,127):
            v,n,tri=flip('poolC',i,504)
            self.assertGreater(len(tri),10000)
            self.assertEqual(v.shape,n.shape)
            self.assertTrue(np.isfinite(v).all() and np.isfinite(n).all())
            self.assertTrue(tri.min()>=0 and tri.max()<len(v))
            highs.append(v[:,2].max())
        print('FLIP 缓存',len(highs),'帧 最高液面',round(float(max(highs)),4),'米')
        self.assertLess(max(highs[:10]),.04)
        self.assertGreater(max(highs[35:]),.18)
        self.assertLess(max(highs),.92)
    def test_hall(self):
        rect=json.loads((D/'hall-framing.json').read_text())
        self.assertEqual(len(rect),12)
        for x,y,r,t in rect.values():self.assertTrue(0<x<r<1920 and 0<y<t<804)
    def test_all_motion(self):
        for file in sorted(D.glob('*-motion.npz')):
            tag=file.name.split('-motion')[0]
            if tag.startswith('layout_'):continue
            motion(tag)
if __name__=='__main__':unittest.main(verbosity=2)
