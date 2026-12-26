from pathlib import Path
D=Path(__file__).resolve().parent
exec((D/'race.py').read_text().split('for i in range(47*8')[0])
ids=[*range(451,481,2),*range(525,545,2),*range(547,569,2),*range(611,657,2),*range(659,737,2)]
ids=[i for i in ids if i%8==5 or (i<481 or 525<=i<569 or 689<=i<=736) and i%8!=1]
for n,i in enumerate(ids):
 frame((i-1)/8)
 for o in [cam]+roots:
  for k in ['location','rotation_euler']:o.keyframe_insert(data_path=k,frame=n+1)
 cam.data.keyframe_insert(data_path='lens',frame=n+1)
s.frame_start=1;s.frame_end=len(ids);r.filepath=str(D/'rough/m');r.use_overwrite=False
(D/'ids.json').write_text(json.dumps(ids))
b.ops.render.render(animation=True)
