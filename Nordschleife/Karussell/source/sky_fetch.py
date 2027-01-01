from pathlib import Path
import os, subprocess, hashlib, json

os.chdir(Path(__file__).resolve().parents[1])
n = "kloppenheim_03"
data = json.loads(
    subprocess.check_output(["curl", "-fsSL", "--retry", "3", "https://api.polyhaven.com/files/" + n])
)["hdri"]["4k"]["hdr"]
p = Path("work/sky.hdr")
if not p.exists():
    subprocess.run(
        ["curl", "-fsSL", "--retry", "3", "--max-time", "180", data["url"], "-o", str(p)], check=True
    )
assert hashlib.md5(p.read_bytes()).hexdigest() == data["md5"]
Path("source/sky.json").write_text(json.dumps(data, indent=2))
