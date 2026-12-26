"""Static, bookmarkable entry points for the offline game."""
from pathlib import Path
root=Path(__file__).resolve().parent/'entries';root.mkdir(exist_ok=True)
for name,mode,caption in [
    ('','studio','摄影棚'),('-Cockpit','cockpit','驾驶舱起步'),('-Studio','studio','环绕摄影棚'),
    ('-Wing','wing','前翼特写'),('-Tyre','tyre','左前轮特写'),('-Controls','controls','方向盘特写'),('-Pit','pit','进站练习'),('-Grid','grid','发车位')]:
    suffix='' if mode=='grid' else '-'+mode
    (root/('SF26'+name+'.html')).write_text(f"""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ferrari SF-26 · 44 ｜ {caption}</title>
<style>html{{background:#100f12;color:#f8f8f7;color-scheme:dark;text-align:center;font:16px system-ui;padding:11vh 2vw}}a{{color:inherit;text-decoration-color:#ef201f;text-underline-offset:8px}}</style>
<a href="../../../index.html#sf26{suffix}">Ferrari SF-26 · 44　进入{caption}</a>
<script>
const mode=location.hash.slice(1)||'{mode}';
const entry=/^(inspect|cockpit|pit|wing|tyre|driver|tail|controls|studio|grid)$/.test(mode)?mode:'{mode}';
location.replace('../../../index.html#sf26'+(entry==='grid'?'':'-'+entry))
</script></html>
""")
