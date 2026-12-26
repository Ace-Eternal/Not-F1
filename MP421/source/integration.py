"""Garage registration and extra inspection cameras in the existing game."""
from pathlib import Path
SRC=Path(__file__).resolve().parent
def integrate(html):
    # Always start with the current game, retaining unrelated circuit work.
    from museum import update
    from wing_views import install
    chrome='// MP421:reflection\n'+(SRC/'wing_mirror.js').read_text().strip()+'\n'+(SRC/'chrome.js').read_text().strip()+'\n'+(SRC/'studio.js').read_text().strip()+'\n// /MP421:reflection'
    if '// MP421:reflection' in html:
        html=html.replace('[-.047,.693,5.12,0,.552,-.602]','[-.067,.966,5.16,0,.536,-.58]')
        a,b=html.split('// MP421:reflection',1)
        return install(update(a+chrome+b.split('// /MP421:reflection',1)[1]))
    def edit(old,new):
        nonlocal html
        assert html.count(old)==1,old
        html=html.replace(old,new)
    edit('// W11:renderer',chrome+'\n// W11:renderer')
    edit("redBull=prepareHybrid('rb20-data');","redBull=prepareHybrid('rb20-data'),mclaren=prepareHybrid('mp421-data');")
    edit('silverArrows.ready,redBull.ready','silverArrows.ready,redBull.ready,mclaren.ready')
    edit('p.rb20?3.6:p.hybrid?', 'p.mp421?3.16:p.rb20?3.6:p.hybrid?')
    edit("['RED BULL • RB20  1','HONDA V6 HYBRID   /   8 SPEED',12600,16000]", """['RED BULL • RB20  1','HONDA V6 HYBRID   /   8 SPEED',12600,16000],
    ['McLAREN • MP4-21  3','2006  /  2.4 V8  /  7 SPEED',18700,20000]""")
    edit('const carId=s.rb20?4:', 'const carId=s.mp421?5:s.rb20?4:')
    edit('on=rpm>=(s.hybrid?', 'on=rpm>=(s.mp421?15300+i*382:s.hybrid?')
    edit('[1.571,.084,37.6,0,.445,-.355]]',"""[1.571,.084,37.6,0,.445,-.355]],
  [[-2.285,.229,29.3,.061,.415,-.678],[-1.571,.102,30.2,0,.438,-.315],[.843,.269,29.3,-.062,.41,.022],
   [3.14159,.29,20.4,0,.402,-1.733],[-1.941,.164,9.7,-.742,.331,-1.688],
   [-2.171,.355,11.9,-.496,.411,-.161],[-1.084,.284,11.9,-.136,.679,.448],[-.067,.966,5.16,0,.536,-.58],
   [.025,.162,16,0,.472,1.72],[1.561,.165,17.3,.22,.532,.176],[3.14159,1.568,52,0,.41,-.5],
   [2.795,.493,11.5,.036,.237,-2.429],[.385,.076,11.6,.104,.32,1.657],[1.571,.091,30.2,0,.422,-.315],
   [1.94,1.001,9.65,.366,.507,.382],[-2.873,.938,12.2,0,.424,-1.809]]""")
    assert html.count("['f97','w11','rb20']")==2
    html=html.replace("['f97','w11','rb20']","['f97','w11','rb20','mp421']")
    edit("'serra','w11','rb20'],factories","'serra','w11','rb20','mp421'],factories")
    edit('makeCar,makeW11,makeRB20];','makeCar,makeW11,makeRB20,makeMP421];')
    edit('nextVehicle=[3,2,0,4,1]','nextVehicle=[3,2,0,4,5,1]')
    edit("const initialCar=location.hash", "const initialCar=['#mp421','#mp421-pit','#mp421-cockpit','#mp421-inspect'].includes(location.hash)?5:location.hash")
    edit("model==='w11',model==='rb20')","model==='w11',model==='rb20',model==='mp421')")
    edit("view:['#cockpit','#rb20-cockpit']", "view:['#cockpit','#rb20-cockpit','#mp421-cockpit']")
    edit("if(location.hash==='#rb20-pit'||location.hash==='#pit')","if(location.hash==='#mp421-pit'||location.hash==='#rb20-pit'||location.hash==='#pit')")
    edit("if(['#rb20-pit','#rb20',","if(['#mp421','#mp421-inspect','#mp421-cockpit','#mp421-pit','#rb20-pit','#rb20',")
    edit('const lightAt=lightingRoute();',"""const lightAt=lightingRoute();
if(location.hash==='#mp421-inspect')inspection.toggle();""")
    edit(' if(car.mirrors)car.mirrors(', ' if(car.reflect)car.reflect(state,snap);\n if(car.mirrors)car.mirrors(')
    return update(html)
