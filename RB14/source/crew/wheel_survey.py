"""Reproducible faceplate measurement against F1i's 710 x 534 control photograph.
Four corners of the LCD define the plane. Unused for fitting, the 20 hardware
centres are landmarks. Distances are image residuals, not metrology tolerances.
"""
from pathlib import Path
from itertools import product
import json
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
PHOTO="https://f1i.com/wp-content/uploads/2018/10/F1-technique-cockpit-red-bull.jpg"
SCREEN=np.array([[224,94],[457,120],[471,246],[243,220]],float)
LANDMARKS=[
    ("DIFF",54,88),("N",109,103),("−10",159,133),("+1",542,178),
    ("RADIO",194,190),("BBAL",161,251),("DRINK",225,315),("BB−",221,275),("BB+",509,312),
    ("TYRE",306,317),("CHARGE",436,331),("FUEL",281,399),("DISP",377,398),
    ("MODE",477,425),("REV",514,355),("MID",561,301),("FAIL",516,230),
    ("PIT",589,162),("PC",651,222),("TORQ",665,161)
]
def geometry(file):
    with file.open("rb") as f:
        header=f.read(20)
        assert header[:4]==b"glTF" and header[16:]==b"JSON"
        doc=json.loads(f.read(int.from_bytes(header[12:16],"little")))
    objs={node["name"]:node for node in doc["nodes"]}
    def bounds(name):
        node=objs[name]
        assert not set(node).intersection({"rotation","translation","matrix","scale"})
        prim=doc["meshes"][node["mesh"]]["primitives"][0]
        data=doc["accessors"][prim["attributes"]["POSITION"]]
        return np.array([data["min"],data["max"]])*1000
    lo,hi=bounds("PCU-8D • driver page")
    ap=np.array([[lo[0],hi[1]],[hi[0],hi[1]],[hi[0],lo[1]],lo[:2]])
    points=[]
    for k,_,_ in LANDMARKS:
        prefix="Thumbwheel" if k in ("BBAL","MID","TORQ","DIFF") else "Silkscreen"
        points.append(bounds(prefix+" • "+k).mean(0))
    return ap,np.array(points)
def project(points,screen,plate):
    rows=[];b=[]
    for (x,y),(u,v) in zip(plate,screen):
        rows.extend([[x,y,1,0,0,0,-x*u,-y*u],[0,0,0,x,y,1,-x*v,-y*v]])
        b.extend([u,v])
    H=np.r_[np.linalg.solve(rows,b),1].reshape(3,3)
    q=np.column_stack([points[:,:2],np.ones(len(points))])@H.T
    return q[:,:2]/q[:,2:]

if __name__=="__main__":
    aperture,model=geometry(ROOT/"RB14.glb")
    altaperture,altmodel=geometry(ROOT/"RB14D.glb")
    assert np.allclose(aperture,altaperture,atol=.001) and np.allclose(model,altmodel,atol=.001)
    target=np.asarray([p[1:] for p in LANDMARKS])
    predicted=project(model,SCREEN,aperture)
    residual=np.linalg.norm(predicted-target,axis=1)
    # Independently move each corner 2 px in both axes. These 256 extreme cases
    # provide a sensitivity range, not a confidence interval or measurement error.
    alternatives=[]
    for offset in product((-2,2),repeat=8):
        uv=project(model,SCREEN+np.reshape(offset,(4,2)),aperture)
        alternatives.append(np.median(np.linalg.norm(uv-target,axis=1)))
    report={
        "reference":PHOTO,
        "photograph_px":[710,534],"lcd_corners_px":SCREEN.tolist(),
        "lcd_dimensions_mm":np.round(np.ptp(aperture,axis=0),3).tolist(),
        "verified_archives":["RB14.glb","RB14D.glb"],
        "method":"Four-corner LCD homography with manual control landmarks. Actuator depth, lens distortion and photo occlusions remain unmodelled. Pixel distances are image-space residuals only.",
        "median_px":round(float(np.median(residual)),3),"max_px":round(float(residual.max()),3),
        "median_px_lcd_corner_sensitivity_pm2":[round(float(min(alternatives)),3),round(float(max(alternatives)),3)],
        "controls":[{"name":k,"manual_px":[u,v],"mesh_mm":list(np.round(xyz,3)),
                     "predicted_px":list(np.round(xy,2)),"distance_px":round(float(d),3)}
                    for (k,u,v),xyz,xy,d in zip(LANDMARKS,model,predicted,residual)]
    }
    dest=ROOT/"crew/checks/wheel-survey.json"
    dest.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    print(dest,report["median_px"],report["max_px"],report["median_px_lcd_corner_sensitivity_pm2"])

    # Compact visual residuals. The drawing uses only coordinates, not a copy
    # of the reference photograph or its editorial annotations.
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1520" height="1030" viewBox="0 0 1520 1030">',
         '<title>RB14 方向盘控制器位置测量</title>',
         '<rect width="1520" height="1030" fill="#080c15"/>',
         '<g font-family="Arial,PingFang SC,sans-serif" fill="#eff5ff">',
         '<text x="68" y="65" font-size="18" letter-spacing="4" fill="#8ac7ff">1996UNO   /   RB14   /   2018</text>',
         '<text x="68" y="121" font-size="40" font-weight="700">方向盘控制器位置测量</text>',
         '<circle cx="80" cy="169" r="9" stroke="#ffbd57" stroke-width="3" fill="none"/>',
         '<text x="101" y="176" font-size="21">照片手工测点</text>',
         '<path d="M300 169h20 M310 159v20" stroke="#88d1ff" stroke-width="3"/>',
         '<text x="328" y="176" font-size="21">模型平面投影</text>',
         '<text x="1455" y="123" font-size="20" fill="#b8c1cf" text-anchor="end">710 × 534 px　 /　 F1i 方向盘特写</text>',
         '<text x="1455" y="170" font-size="26" font-weight="700" text-anchor="end">20 个测点　 /　 偏差中位数 %.1f px</text>'%np.median(residual),
         '<rect x="66" y="211" width="1388" height="705" rx="5" stroke="#293241" fill="#0e1522"/>']
    conv=lambda q:(135+q[0]*1.755,120+q[1]*1.755)
    for x in range(100,700,100):
        xx,_=conv((x,0))
        svg.append(f'<path d="M{xx} 211V916" stroke="#1c293d"/>')
    for y in range(100,500,100):
        _,yy=conv((0,y))
        svg.append(f'<path d="M66 {yy}H1454" stroke="#1c293d"/>')
    pts=" ".join("%.2f,%.2f"%conv(p) for p in SCREEN)
    svg.append(f'<polygon points="{pts}" fill="#0a101a" stroke="#546987" stroke-width="2"/>')
    svg.append('<g transform="translate(743 416) rotate(6)" text-anchor="middle"><text font-size="24" fill="#9eb0c9">LCD 四角校准</text><text y="33" font-size="18" fill="#7c8ea9">95 × 54 mm</text></g>')
    shift={"DIFF":(-16,-36),"N":(0,-32),"−10":(0,-29),"+1":(0,-39),"RADIO":(-12,-29),"PIT":(0,-38),
           "TORQ":(-3,-32),"BBAL":(3,-32),"BB−":(0,-27),"DRINK":(-17,42),"TYRE":(0,-34),"CHARGE":(4,-34),
           "FUEL":(0,43),"DISP":(0,43),"MODE":(0,39),"REV":(43,13),"MID":(27,43),"FAIL":(43,2),"BB+":(-20,-30),"PC":(0,47)}
    for item in report["controls"]:
        n=item["name"]
        x,y=conv(item["manual_px"]);a,b=conv(item["predicted_px"])
        dx,dy=shift[n]
        svg+=[f'<g><title>{n}　/　{item["distance_px"]:.2f} px</title>',
              f'<line x1="{x}" y1="{y}" x2="{a}" y2="{b}" stroke="#677d92" stroke-width="2"/>',
              f'<circle cx="{x}" cy="{y}" r="10" stroke="#ffbd57" stroke-width="3" fill="none"/>',
              f'<path d="M{a-8} {b}h16 M{a} {b-8}v16" fill="none" stroke="#88d1ff" stroke-width="3"/>',
              f'<text x="{x+dx}" y="{y+dy}" font-size="19" font-weight="700" text-anchor="middle">{n}</text></g>']
    svg+=['<text x="68" y="965" fill="#bbc7da" font-size="19">根据屏幕四角校准透视。图中位置随照片裁切、观察角度、按键高度和手工标注而变化。</text>',
          '<text x="68" y="996" fill="#8095b5" font-size="16">照片坐标依据　Nicolas Carpentiers · F1i · 2018.10.31</text></g></svg>']
    dest.with_suffix(".svg").write_text("\n".join(svg)+"\n")
