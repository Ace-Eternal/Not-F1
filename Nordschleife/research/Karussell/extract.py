from pathlib import Path
import numpy as np,laspy,hashlib,collections
raw=Path('lpolpg_32_356_5581_1_rp.laz')
assert hashlib.file_digest(raw.open('rb'),'sha256').hexdigest()=='b6ac9c63b1d635d3365fa072fbe6740259a8a095b39dbfec4670491a67ac8c93'
data=[]; counts=collections.Counter()
with laspy.open(raw) as f:
 for p in f.chunk_iterator(1000000):
  a,b=np.unique(p.classification,return_counts=True);counts.update(dict(zip(a.tolist(),b.tolist())))
  m=(p.x>356710)&(p.x<356850)&(p.y>5581860)&(p.y<5582000)
  q=p[m]
  data.append(np.column_stack([q.x-356710,5582000-np.asarray(q.y),q.z,q.classification,q.point_source_id,q.intensity,q.gps_time]))
print(counts)
a=np.vstack(data);print(a.shape,np.unique(a[:,4],return_counts=True));np.save('points',a)
