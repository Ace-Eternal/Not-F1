"""Adapt the project's unchanged vehicle dynamics and four-wheel road contact to the closed Ring."""

from pathlib import Path
from runpy import run_path


def adapt_dynamics(source: str) -> str:
    # Reuse the same physical axle offsets, collision impulse, combined grip
    # and gravity as the measured Karussell. Only station and input handling
    # differ. The driving controller never edits the drivetrain or velocity.
    sector = Path(__file__).resolve().parents[2] / "Karussell/game/source/physics.py"
    module = run_path(str(sector))
    edit, between = module["_edit"], module["_between"]
    s = module["adapt_dynamics"](source)
    s = edit(s, "s:28,d:0", "s:0,d:0")
    s = edit(s, "  function reset(){setPose(28,null,false)}", """  let grid=0,gridD=null;
  function reset(s=grid,d=s===grid?gridD:null){
    grid=wrapStation(s);gridD=d;setPose(grid,d,false)
  }""")
    s = between(s, "    const q=nearRoad(p.x,p.z);", "    p.s=q.s;p.d=q.d;", """    // Seed on the same carriageway, including at T13 and over bridges.
    const q=krContact.nearest(p.x,p.z,p.s);
    const ds=stationDelta(q.s,p.s);
""")
    s = edit(s, "const braking=foot||pit?.brake>0;", "const braking=foot||pit?.brake>0||keys.krBrake>0;")
    s = edit(s, "Math.min(cap,pit?.power??1)", "Math.min(cap,pit?.power??1,keys.krPower??1)")
    s = edit(s, "(foot?1:(pit?.brake??0))", "(foot?1:(pit?.brake??keys.krBrake??0))")
    return s
