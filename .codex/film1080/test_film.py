# 2026-12-26 Codex。单元、运动学与实拍结果检查。所有验证仅在本机执行。
import sys,unittest,json
from race import *
from validate_motion import *
from spray import state,fade,liquid_mesh,init_spray,droplets,puddle,wake
def decoded_checks(src):
    # 各段拼合时，H.264 关键帧可能重新写入参数集，以解码帧校验和消除容器差异。
    import subprocess
    output=subprocess.check_output(['ffmpeg','-hide_banner','-nostdin','-v','error','-xerror','-threads','4',
                 '-i',str(src),'-map','0:v:0','-fps_mode','passthrough','-f','framecrc','pipe:1'])
    return [line.split(b',')[5].strip() for line in output.splitlines() if not line.startswith(b'#')]

class Choreography(unittest.TestCase):
    def test_extractor(self):
        from blocking import extractor
        # 对每帧前后半个快门采样。切至整车取景的第 1704 帧，风扇不允许跳回静止。
        frames=np.arange(1560,2016)
        angle=np.array([extractor(i) for i in frames])
        self.assertTrue((angle[:3]==0.).all())
        velocity=np.diff(angle)
        self.assertGreater(velocity[30],0)
        self.assertLess(velocity.max(),np.pi)
        self.assertTrue((np.diff(velocity)>-1.e-10).all())
        exposure=[(extractor(i+.275)-extractor(i-.275))*13/(2*np.pi) for i in frames[122:]]
        np.testing.assert_allclose(exposure,3.,atol=1.e-10)
        self.assertAlmostEqual(velocity[143],velocity[144],places=9)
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
        # 用实际绑定的车位和轮程核实 12 个顺次刹停车位。早停的车不会随着镜头移动而滑行。
        cars=np.load(D/'start-motion.npz')['cars'][:,2:-2]
        stops=[]
        for i in sorted(range(12),key=lambda j:rank[j]):
            # 第九车在终点前一帧还差 0.58 微米，使用轨迹完全停稳的帧作为起点。
            at_slot=np.flatnonzero(np.all(cars[i,:,1:3]==slot(i),axis=1))
            first,last=int(at_slot[0]),int(at_slot[-1])
            stops.append(first)
            self.assertEqual(len(at_slot),last-first+1)
            self.assertGreaterEqual(last,864)
            self.assertTrue(np.all(np.diff(cars[i,first:last+1,5:13],axis=0)==0))
        self.assertTrue(496<=stops[0]<=498 and 620<=stops[-1]<=622)
        self.assertTrue(np.isin(np.diff(stops),[11,12]).all())
        print('发车位到达帧',stops)
    def test_shift(self):
        # 从车载段外的快门采样开始到结束，LCD 与声音共用的转速只发生一次大幅回落。
        row=np.asarray(list(w11_readings()))
        np.testing.assert_array_equal(row[:,0],np.arange(-2,195))
        self.assertEqual([row[f+2,2] for f in (48,93,140,191)],[11017,10147,10822,10282])
        shift=row[1:,0][np.diff(row[:,2])<-1100]
        self.assertEqual(shift.tolist(),[90])
        self.assertEqual(83.5+shift[0]/fps,85.375)
        from scipy.io import wavfile
        rate,wav=wavfile.read(D/'mix.wav')
        self.assertEqual((rate,wav.shape),(48000,(5496000,2)))
        for t,hz in [(85.26,584),(85.48,510)]:
            # 在混音成片中读取六缸四冲程的点火基频。
            mid=round(t*rate)
            x=wav[mid-2400:mid+2400].mean(axis=1)
            spec=abs(np.fft.rfft(x*np.hanning(len(x)),n=rate))
            measured=403+np.argmax(spec[403:650])
            self.assertLessEqual(abs(measured-hz),6)
    def test_canopy(self):
        # 复核边缘保持和作用范围。直接比较 EXR 显示变换后的舱内残差，蒙版外保持像素相同。
        from finish import canopy,outlines,read,agx,cv2
        for tag,f in [('win',108),('mirror',140),('mirror',191)]:
            a,_=read(D/'render'/tag/f'{f:05d}.exr')
            agx.applyRGB(a)
            dest=a.copy()
            canopy(dest,tag,f)
            area=np.zeros(a.shape[:2],np.uint8)
            cv2.fillConvexPoly(area,np.rint(outlines(tag)[str(f)]).astype('i4'),255)
            inside=cv2.erode(area,np.ones((11,11),np.uint8))>0
            outside=cv2.dilate(area,np.ones((27,27),np.uint8))==0
            def residual(im):
                gray=cv2.cvtColor(im,cv2.COLOR_RGB2GRAY)
                return np.mean(abs(gray-cv2.medianBlur(gray,3))[inside])
            self.assertLess(residual(dest),.62*residual(a))
            np.testing.assert_array_equal(a[outside],dest[outside])
        src=dest.copy()
        canopy(dest,'win',191)
        np.testing.assert_array_equal(src,dest)
    def test_tower(self):
        from PIL import Image
        readings=[tower_reading(f) for f in range(-2,1106)]
        keys=sorted(set(readings))
        self.assertEqual(len(keys),103)
        self.assertEqual([tower_reading(f) for f in [267,514,678,853,864,944]],[(72,0),(0,0),(0,0),(0,0),(0,0),(77,16)])
        self.assertTrue(all(clock==0 for speed,clock in readings[:867]))
        self.assertTrue(all(tower_reading(f)[0]==0 for f in range(513,865)))
        self.assertTrue(np.all(np.diff(np.array(readings)[866:,0])>=0))
        with Image.open(D/'models/tower.png') as img:
            self.assertEqual(img.size,(6760,6720))
            panel=np.array(img.crop((4,4,516,836)))
        origin=np.load(D/'tests/tower_pixels.npy')[:,:,:3]
        np.testing.assert_array_equal(panel,np.rint(255*origin).astype('uint8'))
    def test_signal_sight(self):
        # 沿桥架 LED 圆心核查两排灯全程可见，能和发车灯专用调色区对齐。
        cam=np.load(D/'start-motion.npz')['views'][2:-2]
        pts=np.array([((2-j)*.656,.062,4.34+k*.193) for j in range(5) for k in (-1,1)])
        lamps=project(pts[None],cam[671:865])
        x,y,d=lamps.transpose(2,0,1)
        self.assertTrue(np.all((x>658)&(x<1254)&(y>84)&(y<243)&(d>10)))
        self.assertTrue(np.all(np.diff(x[:,::2],axis=1)>94))
        self.assertTrue(np.all(y[:,::2]-y[:,1::2]>56))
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
        t=np.arange(0,5,1/(fps*8));times=np.asarray([film_time(j) for j in t])
        v=np.gradient(times,t)
        self.assertTrue(np.all((v>=.049999)&(v<1.00001)))
        np.testing.assert_allclose(v[(t*fps>=73)&(t*fps<=120)],.05,atol=1e-11)
        np.testing.assert_allclose(v[(t*fps<=40)|(t*fps>=125)],1.,atol=1e-11)
        self.assertAlmostEqual(state(104)[1],31.)
        self.assertAlmostEqual(state(102)[2]-state(78)[2],41*.025)
        self.assertTrue(.12<state(90)[2]<.25)
        self.assertTrue(state(125)[2]<3.60<state(126)[2])
        # 只允许前轮升格。后轮碰到液面之前至少半帧已经全速，离开后不降速。
        rear=[state(i)[2]-3.60 for i in range(125,240)]
        np.testing.assert_allclose(np.diff(rear),41/fps,atol=1e-10)
        self.assertLess(abs(mirror(0,31/fps)[0]+1.55-2864.21),.5)
    def test_detail(self):
        from cut import source_frame,chapters,frames,frame_in
        from scipy.io import wavfile
        from mist import windshield
        self.assertEqual((frames,chapters['water'],frame_in('water'),frame_in('hall')),(5544,288,4200,5160))
        old=np.load(D/'water-motion.npz')
        extended=np.load(D/'detail_water-motion.npz')
        n=np.arange(288)
        clock=np.array([splash_clock(f) for f in n])
        np.testing.assert_allclose([splash_frame(f) for f in clock],n,atol=1.e-7)
        self.assertGreaterEqual(np.diff(clock).min(),1/3.-1.e-10)
        # 根据用户截图与旧片三通道差异，图中位置是旧第 103 帧。
        np.testing.assert_allclose(clock[[82,97,130,133,154,169,173,287]],[82,92,103,104,111,121,125,239])
        indices=[int(round(1+2880*state(y)[0])) for y in clock[83:172]]
        self.assertTrue(indices[-1]==175 and min(np.diff(indices))==1)
        pts=np.array([state(y)[0] for y in clock])
        np.testing.assert_allclose(np.diff(pts[97:155]),1/2880.,atol=1.e-11)
        np.testing.assert_allclose(np.diff(pts[173:]),1/48.,atol=1.e-11)
        self.assertTrue(state(clock[173])[2]<3.6<state(clock[174])[2])
        self.assertTrue(178.<windshield()[:,0].min()+extra_water<181.)
        self.assertEqual(extended['views'].shape,(292,9))
        for new,prev in [(slice(0,85),slice(0,85)),(slice(174,None),slice(126,None))]:
            np.testing.assert_array_equal(extended['views'][new],old['views'][prev])
            np.testing.assert_allclose(extended['cars'][0,new,1:],old['cars'][0,prev,1:],atol=4.e-5)
        self.assertTrue(np.all(np.diff(extended['cars'][0,2:-2,5:9],axis=0)>0))
        # 后轴入水、玻璃溅水、追拍三段直接回用原底片和声轨。
        for f in range(172,288):
            file,tag,m=source_frame('water',f)
            self.assertEqual((tag,m),('water',f-48));self.assertTrue(file.exists())
        sr,x=wavfile.read(D/'mix.wav');rate,y=wavfile.read(D/'mix-detail.wav')
        self.assertEqual((sr,rate,len(y)),(48000,48000,5544000))
        self.assertTrue(np.array_equal(x[:4282000],y[:4282000]))
        self.assertTrue(np.array_equal(x[4324000:],y[4372000:]))
        print('前轮最慢段 57 个间隔，用户截图旧第 103 帧对应新 130。尾胎 173 帧起原速，声音保持一致')
    def test_waterside(self):
        from mist import grid,norm
        for tag in ['pulse_water','water']:
            path=D/(tag+'-motion.npz')
            if not path.exists():continue
            data=np.load(path)
            view=data['views'][2:-2]
            self.assertEqual(view.shape,(240,9))
            # 推轨只向赛车前进方向移动。追拍时限制相邻帧角度，生成单段连续甩镜。
            cam=[waterside(f/fps)[0][0] for f in range(240)]
            self.assertTrue(np.all(np.diff(cam)>=-1.e-7))
            self.assertGreater(cam[-1]-cam[0],90.)
            self.assertLess(np.linalg.norm(np.diff(view[:,:3],axis=0),axis=1).max(),.98)
            q=view[:,3:7]
            angles=np.degrees(2*np.arccos(np.abs(np.sum(q[1:]*q[:-1],-1)).clip(0,1)))
            self.assertTrue(5.5<angles.max()<8.2)
            self.assertLess(np.max(np.abs(np.diff(angles))),1.5)
            self.assertAlmostEqual(view[90,7],48.7,places=4)
            projected=[]
            for offset,across in [(1.90,0.),(-1.7,-.0475)]:
                y=data['cars'][0,2:-2,1]+offset
                l,c,r=grid(y).transpose(1,0,2)
                ahead=norm(grid(y+1.62)[:,1]-grid(y-1.62)[:,1])
                normal=norm(np.cross(r-l,ahead))
                pos=c+norm(np.cross(ahead,normal))*(data['cars'][0,2:-2,2]+.845+across)[:,None]+normal*.355
                projected.append(project(np.stack((pos-.355*normal,pos,pos+.355*normal),1),view))
                # 镜头开广角时，轮心在画外仍可能露出胎肩。按完整外圆和内外侧宽度检查。
                across_vec=norm(np.cross(ahead,normal))
                half=.166 if across==0. else .214
                rim=np.stack([pos+across_vec*(sign*half)+.36*(ahead*sin(u)+normal*cos(u))
                              for sign in [-1,1] for u in np.linspace(0,2*pi,96)],1)
                edges=project(rim[114:125],view[114:125])
                if across==0.:self.assertGreater(edges[:,:,0].min(),1980)
                else:self.assertLess(edges[:,:,0].max(),0)
            front,rear=projected
            self.assertTrue(590<front[90,0,1]<690 and front[90,2,1]<0)
            self.assertGreater(front[90,0,1]-front[90,2,1],804)
            self.assertTrue(np.all(np.diff(front[90:117,1,0])>0))
            # 侧箱过画时两轮均离场，后轮单独进画。车尾转过弯后逐渐远离。
            self.assertTrue(np.all((front[111:125,1,0]>2160)&(rear[111:125,1,0]<0)))
            self.assertTrue(rear[125,1,0]<0<rear[126,1,0]<rear[127,1,0]<rear[128,1,0]<1920)
            self.assertLess(abs(rear[127,1,0]-960),140)
            self.assertTrue(np.all((rear[136:,1,0]>670)&(rear[136:,1,0]<1420)))
            self.assertGreater(rear[-1,1,2],45)
    def test_lens_impact(self):
        from mist import windshield,glass
        hits=windshield()
        self.assertGreater(len(hits),30)
        self.assertTrue(np.isfinite(hits).all())
        self.assertTrue(129<hits[:,0].min()<133<hits[:,0].max()<142)
        a=np.ones((804,1920,3),np.float32)
        self.assertIsNone(glass(a,125))
        self.assertTrue(.12<glass(a,138)<.36)
        self.assertTrue(np.isfinite(a).all())
        self.assertIsNone(glass(a,193))
    def test_spray(self):
        src=init_spray(False)
        a=state(74)[0]
        self.assertEqual(len(droplets(a,src)[0]),0)
        a=state(133)[0]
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
    def test_detail_drops(self):
        from spray import shapes,blob,triangles
        # 复用同一种几何模型，单测大小水滴分组后，中心、速度轴和三角形索引仍一一对应。
        models=((blob,triangles),(blob,triangles))
        src=init_spray(True)
        for f in [83,96,107,130,154,171]:
            t=state(splash_clock(f))[0]
            c,r,v=droplets(t,src)
            pair=shapes(c,r,v,.228/2880,models)
            if not len(r):
                self.assertIsNone(pair)
                continue
            points,faces=pair
            self.assertEqual(points.shape,(len(r)*len(blob),3))
            self.assertEqual(faces.shape,(len(r)*len(triangles),3))
            order=np.argsort(r>.0017,kind='stable')
            xyz=points.reshape(len(r),len(blob),3)
            np.testing.assert_allclose(xyz.mean(axis=1),c[order],atol=2.e-6)
            self.assertTrue(np.isfinite(xyz).all())
            refs=faces.reshape(len(r),-1)//len(blob)
            self.assertTrue((refs==np.arange(len(r))[:,None]).all())
            # 水珠最长轴与切平面内的运动方向一致。
            delta=xyz-c[order,None,:]
            values,basis=np.linalg.eigh(delta.transpose(0,2,1)@delta)
            velocity=v[order]/np.linalg.norm(v[order],axis=1)[:,None]
            self.assertGreater(float(np.abs((basis[:,:,-1]*velocity).sum(1)).min()),.999)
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
    def test_launch_mist(self):
        from trackmist import pools,ripple
        from finish import read
        src=pools('start')
        self.assertTrue(np.isfinite(src).all() and (np.diff(src[:,0])>=0).all())
        self.assertTrue(930.<src[0,0]*fps<934.)
        self.assertGreater(len(src),50000)
        approach=pools('start',True)
        self.assertTrue(approach[0,0]<0<approach[-1,0] and (approach[-1,0]+.356)*fps<314)
        self.assertLess(np.max(approach[:,7]),np.max(src[:,7]))
        # 收油进位、停车、刚起步和镜头结束时不应添加雾层。
        empty=np.zeros((804,1920,3),np.float32)
        for f in [-1,314,672,864,919,928,1104]:
            self.assertIsNone(ripple(empty,None,f,tag='start'))
        self.assertIsNone(ripple(empty,np.zeros((804,1920)),1053,tag='start'))
        self.assertFalse(empty.any())
        for f in [29,66,95,111,172]:
            blank=empty.copy()
            n,peak,mean=ripple(blank,None,f,tag='start')
            self.assertTrue(0.<peak<.44 and 0.<mean<.001)
            self.assertTrue(np.isfinite(blank).all() and blank.any())
        # 近处赛车挡住其后方的水雾，干地亮度保持原样。
        for f in (944,988,1030,1053,1087,1103):
            _,z=read(D/'tests/depth_start'/f'{f:05d}.exr')
            self.assertGreater((z<100.).sum(),20000)
            self.assertLess(z.min(),18.)
            blank=empty.copy()
            n,peak,mean=ripple(blank,None,f,tag='start')
            self.assertTrue(.01<peak<.44 and 0.<mean<.001)
            self.assertTrue(np.isfinite(blank).all())
            self.assertFalse(blank[:210].any())
            no_cars=ripple(empty.copy(),np.full_like(z,1000.),f,tag='start')
            self.assertLess(n,no_cars[0])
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
    @unittest.skipUnless((D/'fluid/poolDetail/cache/mesh/fluid_mesh_0175.bobj.gz').exists(),'等待前轮高帧率液面烘焙')
    def test_dense_surface(self):
        from liquid import flip
        # 全速段接回原液面。本次只检查加长的前轮段和两处交界。
        indices={f:int(round(1+2880*state(splash_clock(f))[0])) for f in range(83,172)}
        self.assertEqual([indices[f] for f in (83,97,130,154,171)],[28,55,88,112,175])
        self.assertEqual(list(indices.values())[14:72],list(range(55,113)))
        self.assertEqual(len(set(indices.values())),89)
        self.assertIsNone(liquid_mesh(splash_clock(83),dense=True))
        heights=[]
        for i in range(1,176):
            v,n,tri=flip('poolDetail',i,504)
            self.assertEqual(v.shape,n.shape,i)
            self.assertGreater(len(tri),10000,i)
            self.assertTrue(np.isfinite(v).all() and np.isfinite(n).all(),i)
            self.assertTrue(0<=tri.min() and tri.max()<len(v),i)
            heights.append(float(v[:,2].max()))
        self.assertLess(max(heights[:24]),.04)
        self.assertTrue(.11<max(heights)<.92)
        print('前轮液面 175 步，峰值 %.4f 米，前轮特写逐帧独立取样'%max(heights))
        for f in (97,110,130,145,154,169,170,171):
            v,tri=liquid_mesh(splash_clock(f),dense=True)
            self.assertTrue(np.isfinite(v).all() and len(tri)>0,f)
            self.assertTrue(0<=tri.min() and tri.max()<len(v),f)
            crest=v[(v[:,0]>.15)&(v[:,2]>.04)]
            if f>=130:
                self.assertGreater(len(crest),100,f)
                self.assertGreater(float(crest[:,2].max()),.055,f)
            print('特写',f,'模拟步',indices[f],'水冠 %.3f 米'%float(v[:,2].max()),'外侧顶点',len(crest))
    def test_hall(self):
        rect=json.loads((D/'hall-framing.json').read_text())
        self.assertEqual(len(rect),12)
        for x,y,r,t in rect.values():self.assertTrue(0<x<r<1920 and 0<y<t<804)
    def test_all_motion(self):
        for file in sorted(D.glob('*-motion.npz')):
            tag=file.name.split('-motion')[0]
            if tag.startswith('layout_'):continue
            motion(tag)
class FilmPrint(unittest.TestCase):
    folder=D/'cut'
    def test_end_title(self):
        import cv2
        from cut import project_name,title_frames,frames,delivery,masters,inspect
        self.assertEqual(project_name,'NOT-F1')
        self.assertEqual((frames,title_frames),(5544,120))
        names=[(delivery/'NOT-F1-Ending-1080p.mp4',384),(delivery/'NOT-F1-Final-1080p.mp4',frames),
               (masters/'NOT-F1-Final-1080p-ProRes.mov',frames)]
        for path,n in names:
            inspect(path,n+title_frames,True)
            # 逐个验证最后一幅展厅画面、硬切后的首帧及片尾末帧。纯黑背景只允许六个字形。
            cap=cv2.VideoCapture(str(path))
            try:
                for f in (n-1,n,n+title_frames-1):
                    self.assertTrue(cap.set(cv2.CAP_PROP_POS_FRAMES,f))
                    ok,x=cap.read()
                    self.assertTrue(ok)
                    y=cv2.cvtColor(x,cv2.COLOR_BGR2GRAY)
                    if f<n:
                        self.assertGreater(float(y[138:942].mean()),30.)
                        continue
                    mask=(y>125).astype(np.uint8)
                    parts=cv2.connectedComponentsWithStats(mask)[2][1:]
                    self.assertEqual(len(parts),6)
                    parts=parts[parts[:,0].argsort()]
                    self.assertLess(parts[3,3],32)
                    x0,y0,w,h=cv2.boundingRect(mask)
                    self.assertLessEqual(abs(x0+w/2-960)+abs(y0+h/2-540),2)
                    self.assertTrue(688<=w<=696 and 145<=h<=151)
                    self.assertLess(float(np.ptp(x.astype(np.int16),axis=2).mean()),.1)
                    y[y0-12:y0+h+12,x0-12:x0+w+12]=0
                    self.assertLessEqual(int(y.max()),5)
                self.assertFalse(cap.read()[0])
            finally:cap.release()
    def test_original_film_preserved(self):
        import subprocess
        from cut import masters,delivery,frames,title_frames
        def payload(path):
            out=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-map','0:v:0',
                  '-c:v','copy','-f','framecrc','pipe:1'])
            return [l.split(b',')[5].strip() for l in out.splitlines() if not l.startswith(b'#')]
        def samples(path):
            out=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),
                '-map','0:a:0','-f','f32le','pipe:1'])
            return np.frombuffer(out,dtype='<f4').reshape(-1,2)
        for root,suffix in [(delivery,'.mp4'),(masters,'-ProRes.mov')]:
            src=root/('NOT-F1-Cinema-1080p'+suffix)
            dst=root/('NOT-F1-Final-1080p'+suffix)
            original=payload(src);new=payload(dst)
            self.assertEqual(len(new),frames+title_frames)
            self.assertEqual(original,new[:frames])
            if suffix=='.mp4':self.assertEqual(new[-504:],payload(delivery/'NOT-F1-Ending-1080p.mp4'))
            old=samples(src)[:frames*1000];audio=samples(dst)[:len(new)*1000]
            self.assertEqual(len(audio),5664000)
            peak=float(abs(audio[:len(old)]-old).max())
            print(dst.name,'原片视频包逐帧相同。音轨峰值差',peak,flush=True)
            self.assertLessEqual(peak,.00025 if suffix=='.mp4' else 0.)
            self.assertEqual(float(abs(audio[len(old)+2048:]).max()),0.)
    def test_detail_cadence(self):
        from cut import delivery
        import subprocess
        def clip(name):
            raw=subprocess.check_output(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(delivery/(name+'.mp4')),
                '-an','-filter_threads','2','-vf','scale=480:270:flags=area,crop=480:200:0:34,format=gray',
                '-fps_mode','passthrough','-f','rawvideo','pipe:1'])
            return np.frombuffer(raw,np.uint8).reshape(-1,200,480).astype(np.int16)
        old=clip('RB20-Forest-1080p')
        self.assertEqual(len(old),240)
        targets=['RB20-Detail-Preview']
        if (delivery/'RB20-Water-Detail-1080p.mp4').exists():
            targets.append('RB20-Water-Detail-1080p')
        for name in targets:
            new=clip(name)
            self.assertEqual(len(new),288)
            # 用真实解码画面的胎面和侧箱匹配旧镜，检验 19 个间隔是否对应到 57 个。
            poses=old[87:117,:149,100:]
            matches=np.array([np.abs(poses-p[:149,100:]).mean((1,2)).argmin()+87 for p in new[97:155]])
            np.testing.assert_array_equal(matches,np.rint(92+np.arange(58)/3))
            movement=np.abs(np.diff(new,axis=0)).mean((1,2))
            self.assertGreater(float(movement.min()),1.)
            before=np.abs(np.diff(old[92:112],axis=0)).mean((1,2))
            self.assertLess(np.median(movement[97:154]),np.median(before))
            # 进入慢放前与后轮出画后的原片逐帧对位。半分辨率预览有色度采样对齐产生的画幅取整误差。
            diff=np.abs(np.concatenate((new[:83]-old[:83],new[172:]-old[124:]))).mean((1,2))
            self.assertLess(float(diff.max()),8.0 if name.endswith('Preview') else 2.)
            print(name,'前轮 58 帧与旧镜位置匹配，无重复帧，未变速区最大平均亮度偏差 %.3f / 255'%float(diff.max()))
    def test_dashboard(self):
        import cv2
        from scipy.interpolate import RegularGridInterpolator
        # 由 Blender 测出 5 个时刻左右端和中央灯珠的投影。中间插值和三维位置最大相差 3 像素。
        anchors=[[[696,241],[964,236],[1216,232]],[[684,242],[963,238],[1229,233]],
                 [[670,244],[961,240],[1245,237]],[[657,245],[958,244],[1263,243]],
                 [[651,246],[956,248],[1275,250]]]
        grid=RegularGridInterpolator(([0,30,59,89,119],[0,7,14]),anchors)
        positions=grid(np.mgrid[:120,:15].transpose(1,2,0))
        def check(im,index,top=0):
            level=ignition(index)[3]
            scale=im.shape[1]/1920
            for i,(x,y) in enumerate(positions[index]):
                x,y,r=round(x*scale),round(y*scale)+top,round(5*scale)
                peak=im[y-r:y+r+1,x-r:x+r+1].mean((0,1)).max()
                if level>=i+.65:self.assertGreater(peak,195.,(index,i))
                if level<i-.1 or level==0:self.assertLess(peak,170.,(index,i))
        for frame in (0,24,43,60,77,86,90,119):
            check(cv2.imread(str(D/'tests/ignition'/f'{2016+frame:05d}.png')),frame)
        if (self.folder/'studio.mp4').exists():
            cap=cv2.VideoCapture(str(self.folder/'studio.mp4'))
            try:
                self.assertTrue(cap.set(cv2.CAP_PROP_POS_FRAMES,2016))
                for f in range(120):
                    ok,im=cap.read()
                    self.assertTrue(ok)
                    check(im,f,138)
                print('点火段 120 帧，逐帧核对 15 个灯位')
            finally:cap.release()
    @unittest.skipUnless((D/'cut/hall.mp4').exists(),'等待展厅完整编码')
    def test_gallery_end(self):
        # 最终画幅内 6+5+1 辆车分列。按选定机位的实测位置复查馆名、十一块立式铭牌和中央地面铭牌的对比度。
        import cv2
        caps=cv2.VideoCapture(str(self.folder/'hall.mp4'))
        try:
            self.assertTrue(caps.set(cv2.CAP_PROP_POS_FRAMES,383))
            ok,picture=caps.read()
            self.assertTrue(ok)
            self.assertFalse(caps.read()[0])
        finally:
            caps.release()
        gray=cv2.cvtColor(picture[138:942],cv2.COLOR_BGR2GRAY)
        plates=[(960,77),(270,193),(580,209),(837,214),(1082,214),(1340,209),
                (1649,193),(355,438),(680,425),(960,421),(1241,425),(1562,438),(960,740)]
        for x,y in plates:
            patch=gray[y-10:y+10,x-28:x+28]
            self.assertGreater(np.ptp(np.percentile(patch,[3,96])),90.,(x,y))
    @unittest.skipUnless((D/'cut/start.mp4').exists(),'等待十二车起跑段成片')
    def test_start_lights(self):
        # 在已编码的影片中读取两排灯。正常亮红需要同时出现足够的红色亮度与红绿、红蓝差值。
        import cv2
        frames=np.load(D/'start-motion.npz')['views'][2:-2]
        centers=np.array([((2-j)*.656,.062,4.34+k*.193) for j in range(5) for k in (-1,1)])
        cap=cv2.VideoCapture(str(self.folder/'start.mp4'))
        try:
            self.assertTrue(cap.isOpened())
            self.assertTrue(cap.set(cv2.CAP_PROP_POS_FRAMES,669))
            key=[]
            for i in range(669,869):
                ok,im=cap.read()
                self.assertTrue(ok)
                vals=[]
                for x,y,_ in project(centers[None],frames[i:i+1])[0]:
                    col,row=round(x),138+round(y)
                    blue,green,red=im[row-10:row+11,col-10:col+11].mean(axis=(0,1))
                    vals.append(red-max(green,blue) if red>192 else 0.)
                # 正面阳光点亮未通电的红色灯罩，采用两种曝光实测中间值区分发光和反光。
                lit=np.array(vals)>123.
                if i in (669,674,710,746,782,818,862,866):
                    key.append((i,int(lit.sum())))
                if all(abs(i-j)>1 for j in (672,708,744,780,816,864)):
                    expected=np.repeat((672+np.arange(5)*36<=i)&(i<864),2)
                    np.testing.assert_array_equal(lit,expected,err_msg=f'发车帧 {i} 实测红色差值 {vals}')
            print('起跑灯实测帧与点亮数',key)
        finally:
            cap.release()
    def test_sound(self):
        from scipy.io import wavfile
        from scipy.signal import resample_poly
        import subprocess
        from cut import frame_in,chapters,delivery
        sr,pcm=wavfile.read(D/'mix.wav')
        self.assertEqual(sr,48000)
        for name,tag,n in [('Grid-Flyby','fly',648),('RB20-Forest','water',240),
                     ('NOT-F1-Race','onboard',1104),('NOT-F1-Spray','water',720),
                     ('NOT-F1-Track','fly',2856),('RB20-Water-Detail','water',288),
                     ('NOT-F1-Track-v2','fly',2904),('NOT-F1-Cinema','studio',sum(chapters.values()))]:
            path=delivery/(name+'-1080p.mp4')
            revised=name in ('NOT-F1-Cinema','RB20-Water-Detail','NOT-F1-Track-v2')
            if revised and not path.exists():continue
            offset=frame_in(tag)*1000
            mix=wavfile.read(D/'mix-detail.wav')[1] if revised else pcm
            ref=mix[offset:offset+n*1000].copy()
            if name!='NOT-F1-Cinema':
                ref[:2304]*=(np.arange(2304)/2304)[:,None]
                ref[-4800:]*=(1-np.arange(4800)/4800)[:,None]
            decoded=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),
                '-map','0:a:0','-ac','2','-ar','48000','-f','f32le','pipe:1'])
            x=np.frombuffer(decoded,'<f4').reshape(-1,2)[:len(ref)]
            self.assertEqual(x.shape,ref.shape)
            # 每秒两端多读几毫秒，重采样时不在拼接处人为产生跳变。
            peak=0.
            for j in range(0,len(x),sr):
                l=max(j-192,0)
                v=resample_poly(x[l:j+sr+192],4,1,axis=0)
                peak=max(peak,float(np.max(np.abs(v[(j-l)*4:(j-l+sr)*4]))))
            snr=10*np.log10(np.sum(ref**2)/np.sum((ref-x)**2))
            delta=float(np.abs(ref-x).max())
            print(name,'四倍采样峰值 %.2f dBTP，信噪比 %.2f dB，解码最大误差 %.4f'%(20*np.log10(peak),snr,delta))
            self.assertTrue(np.isfinite(x).all() and 0<peak<.89 and snr>38 and delta<.05,name)
    @unittest.skipUnless((D/'master/NOT-F1-Cinema-1080p-ProRes.mov').exists(),'等待 10 位剪辑母版')
    def test_editing_master(self):
        import subprocess
        from cut import chapters,inspect
        reel=D/'master/NOT-F1-Cinema-1080p-ProRes.mov'
        inspect(reel,sum(chapters.values()),True)
        # 帧内编码可以直接比较每张图的码流。独立确认 PCM 逐个采样与浮点母带转 24 位的结果一致。
        def packets(src):
            out=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(src),
                '-map','0:v:0','-c:v','copy','-f','framecrc','pipe:1'])
            return [line.split(b',')[5].strip() for line in out.splitlines() if not line.startswith(b'#')]
        stream=packets(reel)
        n=0
        for tag,count in chapters.items():
            clip=packets(D/'cut'/(tag+'-hq.mov'))
            self.assertEqual(len(clip),count)
            self.assertEqual(stream[n:n+count],clip,tag)
            n+=count
        self.assertEqual(n,len(stream))
        def audio(src):
            return subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(src),
                '-map','0:a:0','-c:a','pcm_s24le','-f','s24le','pipe:1'])
        mix=audio(reel)
        self.assertEqual(len(mix),n*1000*2*3)
        self.assertTrue(mix==audio(D/'mix-detail.wav'))
        print('ProRes 校验',n,'帧，24 位 PCM 的两个声道各',n*1000,'采样')
    @unittest.skipUnless((R/'NOT-F1/NOT-F1-Cinema-1080p.mp4').exists(),'等待 1080p 最终封装')
    def test_master_frames(self):
        # 比较解码后的整帧校验值，消除容器头、GOP 边界和时基对比较的影响。
        from cut import chapters
        reel=decoded_checks(R/'NOT-F1/NOT-F1-Cinema-1080p.mp4')
        self.assertEqual(len(reel),sum(chapters.values()))
        n=0
        for tag,count in chapters.items():
            shot=decoded_checks(D/'cut'/(tag+'.mp4'))
            self.assertEqual(len(shot),count)
            self.assertEqual(shot,reel[n:n+count],tag)
            n+=count
        print('全片校验',n,'帧与 9 段母版像素逐帧相同')
# 2026-12-27 Codex。新旧两个版本分别验证。原有的正片回归继续覆盖原版。
class CinemaGrade(unittest.TestCase):
    folder=D/'cut/film'
    def test_curve(self):
        from cut import film_print,strength
        for tag in ('studio','fly','water','hall'):
            scene=tag if tag in ('studio','hall') else 'road'
            table=film_print(scene,strength(tag))
            ramp=np.repeat(np.linspace(0,1,4097,dtype=np.float32)[:,None],3,1)
            table.applyRGB(ramp)
            luma=ramp@np.array([.2126,.7152,.0722])
            self.assertTrue(np.isfinite(ramp).all() and np.all(np.diff(luma)>0),tag)
            self.assertTrue(0.<luma[0]<.03 and .95<luma[-1]<1.,tag)
            self.assertLess(float(np.ptp(ramp[-1])),.003,tag)
            self.assertGreater(ramp[512,2],ramp[512,0])
            self.assertGreater(ramp[3072,0],ramp[3072,2])
            # 红灯、黄字和青色涂装在极亮处仍能分辨。
            patches=np.array([[1.,.08,.02],[.95,.83,.045],[.03,.79,.78]],np.float32)
            table.applyRGB(patches)
            r,y,c=patches
            self.assertGreater(r[0]-max(r[1:]),.6)
            self.assertGreater(min(y[:2])-y[2],.50)
            self.assertGreater(min(c[1:])-c[0],.50)
    def test_grain(self):
        from cut import H,W,film_texture,strength
        def sample(n):
            a=np.full((H,W,3),.5,np.float32)
            return film_texture(a,'water',130,strength('water'),True,n)
        a=sample(4330)
        np.testing.assert_array_equal(a,sample(4330))
        b=sample(4331)
        # 颗粒为亮度扰动，同一帧可复现，相邻帧不能出现粘在屏幕上的纹理。
        np.testing.assert_array_equal(a[:,:,0],a[:,:,2])
        self.assertLess(abs(float(a.mean())-.5),.0001)
        self.assertTrue(.003<float(a.std())<.011)
        self.assertGreater(float((b-a).std()),1.32*float(a.std()))
    def test_water_exposure(self):
        from cut import chapters,film_exposure,source_frame
        values=np.array([film_exposure('water',i) for i in range(chapters['water'])])
        self.assertLess(abs(np.diff(values)).max(),.018)
        self.assertLess(np.ptp(values[97:151]),1e-6)
        self.assertEqual([source_frame('water',n)[2] for n in (171,172)],[171,124])
        self.assertLess(values[172],values[171])
    def test_contact(self):
        from cut import final_look,strength
        for tag,n in [('studio',475),('fly',346),('water',130),('start',818),('hall',320)]:
            before=final_look(tag,n)
            after=final_look(tag,n,film=strength(tag))
            self.assertTrue(.01<abs(after-before).mean()<.075,tag)
            def luma(a):return a@np.array([.2126,.7152,.0722],np.float32)
            x,y=luma(before),luma(after)
            self.assertLess(abs(float(x.mean()-y.mean())),.05,tag)
            self.assertGreater(float(y.std()),float(x.std()),tag)
            self.assertLess((y<.01).mean()+(y>.985).mean(),.001,tag)
            print(tag,n,'调色前后平均亮度与标准差',np.round([x.mean(),y.mean(),x.std(),y.std()],4))
    def test_film_cues(self):
        for tag,check in [('studio',FilmPrint.test_dashboard),('start',FilmPrint.test_start_lights),
                          ('hall',FilmPrint.test_gallery_end)]:
            with self.subTest(chapter=tag):
                self.assertTrue((self.folder/(tag+'.mp4')).is_file(),tag)
                check(self)
    def test_printed_delivery(self):
        import subprocess
        from cut import masters,delivery,frames,title_frames,inspect,chapters
        def packets(path):
            data=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),
                '-map','0:v:0','-c:v','copy','-f','framecrc','pipe:1'])
            return [l.split(b',')[5].strip() for l in data.splitlines() if not l.startswith(b'#')]
        def sound(path):
            return subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),
                '-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','pipe:1'])
        for root,suffix,ext in [(delivery,'.mp4','.mp4'),(masters,'-ProRes.mov','-hq.mov')]:
            src=root/('NOT-F1-Final-1080p'+suffix)
            dst=root/('NOT-F1-Film-1080p'+suffix)
            inspect(dst,frames+title_frames,True)
            self.assertEqual(sound(src),sound(dst))
            before,after=packets(src),packets(dst)
            self.assertEqual(len(after),frames+title_frames)
            self.assertEqual(before[frames:],after[frames:])
            changed=sum(x!=y for x,y in zip(before[:frames],after[:frames]))
            self.assertGreater(changed,frames*.998)
            # H.264 对比逐帧解码像素，帧内编码的 ProRes 可直接核对完整帧包。
            read_frame=decoded_checks if ext=='.mp4' else packets
            content=read_frame(dst) if ext=='.mp4' else after
            pos=0
            for tag,count in chapters.items():
                shot=read_frame(self.folder/(tag+ext))
                self.assertEqual(len(shot),count)
                self.assertEqual(shot,content[pos:pos+count],tag)
                pos+=count
            self.assertEqual(pos,frames)
            print(dst.name,'已调色帧包',changed,'标题 120 帧与音频均沿用终版',sound(dst).decode().strip())
if __name__=='__main__':unittest.main(verbosity=2)
