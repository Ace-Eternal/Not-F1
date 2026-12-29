"""Insert a single entrance in the current main game and the dedicated garage, preserving other edits."""
from pathlib import Path
import tempfile,os
root=Path(__file__).resolve().parents[2]
def insert(file,anchor,block):
    data=file.read_bytes();before=file.stat().st_mtime_ns
    if b'class="hallDoor"' in data:return
    assert data.count(anchor.encode())==1,file
    out=data.replace(anchor.encode(),block.encode())
    with tempfile.NamedTemporaryFile(dir=file.parent,delete=False) as f:
        f.write(out)
    assert before==file.stat().st_mtime_ns
    os.chmod(f.name,file.stat().st_mode&0o777)
    os.replace(f.name,file)
insert(root/'index.html','<h2>PAUSED</h2>', '''<a class="hallDoor" style="float:right;position:relative;z-index:1;display:flex;align-items:center;gap:12px;color:var(--gold);text-decoration:none;font-size:13px;letter-spacing:1.2px;padding:9px 13px;margin-top:20px;border:1px solid #ffb74080;background:#ffffff0b;border-radius:3px;pointer-events:auto" href="Hall/index.html" target="_blank" rel="noopener" title="WASD 步行 · 鼠标转向">赛车展厅　↗</a><h2>PAUSED</h2>''')
insert(root/'Garage/index.html','</header><main>', '''</header>
<a class="hallDoor" href="../Hall/index.html" style="display:flex;align-items:center;justify-content:space-between;gap:1rem;min-height:102px;margin:20px 0;padding:24px;border-radius:8px;color:#ffe2af;background:linear-gradient(90deg,#08090afb,#0a0b0d20 68%,#0a0b0dad),url('../Hall/Gallery.jpg') center 43%/cover">
<span><b style="font-size:21px;color:#ffe2af">赛车展厅</b><br><span style="display:inline-block;margin-top:9px;color:#fff">14 辆展车　·　WASD 步行　·　鼠标转向</span></span><span style="font-size:25px">↗</span></a>
<main>''')
