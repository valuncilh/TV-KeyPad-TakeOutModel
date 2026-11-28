#!/usr/bin/env python3
"""Export three full-cap fit samples; same geometry as nominal model except cross width.
Optional switch support plate with spacers is a reference design, not a fourth enclosure part.
"""
from pathlib import Path
import sys,json
import cadquery as cq
import trimesh
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'freecad/TVKeypad'))
from tv_keypad_geometry import build,DEFAULTS
out=ROOT/'models'/'fit-tests';out.mkdir(exist_ok=True)
def export(shape,path):
    bb=shape.BoundingBox(); s=shape.translate((-bb.xmin,-bb.ymin,-bb.zmin))
    cq.exporters.export(s,str(path),tolerance=.035,angularTolerance=.12)
    mesh=trimesh.load_mesh(path)
    assert shape.isValid() and len(shape.Solids())==1 and mesh.is_watertight and len(mesh.split(only_watertight=False))==1 and mesh.volume>0
for width in (1.17,1.27,1.37):
    m=build({'socket_width':width},'cadquery')
    cap=next(o for n,o,c in m['parts'] if n=='Keycap_Right')
    export(cap,out/('Keycap_Right_slot_'+str(round(width*100))+'.stl'))
# Optional support plate: nominal MX switch plate 1.5 mm, 5 mm from PCB top to flange underside.
# The support plate must be fitted to the actual PCB, not used blindly.
m=build(backend='cadquery');p=m['params']; b=m['box']; z=p['pcb_z']+p['pcb_t']; platez=z+3.5
plate=b(p['pcb_x'],p['pcb_y'],platez,p['pcb_l'],p['pcb_w'],1.5)
for i in range(4):
    x=p['key_x0']+i*p['pitch']; y=p['key_y']; plate=plate.cut(b(x-7.1,y-7.1,platez-.1,14.2,14.2,1.7))
for i in range(1,5):
    x,y=p[f'p{i}x'],p[f'p{i}y']; plate=plate.fuse(cq.Solid.makeCylinder(2.1,3.6,cq.Vector(x,y,z)))
    plate=plate.cut(cq.Solid.makeCylinder(p['pcb_hole']/2,5.2,cq.Vector(x,y,z-.1)))
plate=plate.clean()
# Nominal assembly only: unknown electronics on PCB upper face not included.
for n,o,c in m['parts'][1:3]+m['refs_local']:
    v=plate.intersect(o).Volume()
    assert v<1e-4,(n,v)
export(plate,out/'Optional_SwitchSupport.stl');cq.exporters.export(plate,str(out/'Optional_SwitchSupport.step'))
print('PASS: 3 fit-test caps and optional switch support; nominal clearance checks')
