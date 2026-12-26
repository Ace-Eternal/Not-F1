import bpy,sys,json
from pathlib import Path
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'src'))
from timeline import cuts,group
allowed={'W11','RB20','MP421','UNO X-01 Unlimited • 01'}
assert len(cuts)==28 and sum(b-a+1 for model,a,b in cuts.values())==720
report={}
for shot,(model,a,b) in cuts.items():
 p=D/'shots'/(shot+'.blend')
 with bpy.data.libraries.load(str(p),link=False) as (lib,out):
  cars=set(lib.objects)&allowed
  excluded=[key for key in lib.objects if key in ('Hero','Aurora Serra','Veloce GT 3.2','F97helmet','F97wheel') or key.startswith('Hero.')]
  expected=allowed if shot in group else set() if model=='title' else {model if model!='X01' else 'UNO X-01 Unlimited • 01'}
  assert not excluded and expected==cars,(shot,expected,excluded,cars)
  report[shot]={'range':[a,b],'cars':sorted(cars)}
print('Validated',len(report),'shots.')
(D/'logs/roster.json').write_text(json.dumps(report,ensure_ascii=False,indent=1))
