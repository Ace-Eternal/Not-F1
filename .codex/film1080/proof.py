# 2026-12-26 Codex，以原始线性帧验收近轮尾流、锐度和对焦。
from finish import *
import time
from dust import dust
from mist import scatter
from trackmist import ripple
tag=sys.argv[1]
tests=D/'tests'/('review_'+tag+('_forest' if tag=='water' else ''))
tests.mkdir(exist_ok=True,parents=True)
for n in map(int,sys.argv[2:]):
    # 同一帧有试渲和成片时，以成片的原始线性帧为准。
    src=D/'render'/tag/f'{n:05d}.exr'
    if not src.exists():src=D/'tests'/tag/f'{n:05d}.exr'
    if not src.exists():continue
    a,z=read(src)
    before=time.monotonic()
    stats=None
    if tag=='fly':stats=dust(a,z,n,float(os.getenv('DUST','1.')))
    if tag in ('onboard','battle','start'):stats=ripple(a,z,n,float(os.getenv('MIST','1.')),tag)
    if tag in ['mirror','water']:stats=scatter(a,z,tag,n,float(os.getenv('MIST','1.'))) 
    if z is not None:z=tuple(np.percentile(np.minimum(z,1000),[0,50,90]).round(3).tolist())
    print(n,'Z',z,'雾度',stats,'范围',np.percentile(a,[1,50,99]).round(3),flush=True)
    save(tests/f'{n:05d}.png',grade(a,tag,n,float(os.getenv('LIGHT','0'))))
    print(n,round(time.monotonic()-before,3),'s',flush=True)

