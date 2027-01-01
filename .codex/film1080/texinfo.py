# 2026-12-26 Codex，计算赛道和车队的像素预算，优先保留沥青与标线。
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from road import *
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;env(s)
with (D/'tex.jsonl').open('w',encoding='utf8') as stream:
    seen=set()
    for n in ['ENV',*names]:
        if n!='ENV':vehicle(n)
        images=[im for im in b.data.images if im.name not in seen]
        seen.update(im.name for im in images)
        dat=[(im.name,im.size[0],im.size[1],im.is_float) for im in images]
        print(json.dumps([n,dat],ensure_ascii=False),file=stream,flush=True)

