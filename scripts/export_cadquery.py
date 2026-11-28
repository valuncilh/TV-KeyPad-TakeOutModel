#!/usr/bin/env python3
"""Independent build, checks and STEP/STL export (no FreeCAD needed)."""
import argparse, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'freecad/TVKeypad'))
from tv_keypad_geometry import build, DEFAULTS
from relabel_step import relabel

def validate(m):
    return {'parameters':m['params'],'key_surface_depth_mm':m['key_depth'], 'normal':m['normal'], 'wall_mount_volume_mm3':m['wall_volume'], 'tube_end_gross_area_mm2':m['contact_area'], 'tube_axis_length_mm':m['tube_length'], 'estimated_socket_ceiling_gap_mm':m['stem_gap'],'switch_guide_is_assumed':True, 'checks':[{'name':n,'intersection_mm3':v} for n,v in m['checks']]}

def main():
    import cadquery as cq, trimesh
    ap=argparse.ArgumentParser(); ap.add_argument('--params',type=Path); ap.add_argument('--output',type=Path,default=ROOT/'models'); ap.add_argument('--check-only',action='store_true'); a=ap.parse_args()
    p=json.loads(a.params.read_text()) if a.params else DEFAULTS
    m=build(p,'cadquery',thorough=True); result=validate(m)
    if not a.check_only:
        root=a.output; (root/'STEP').mkdir(parents=True,exist_ok=True); (root/'STL').mkdir(parents=True,exist_ok=True)
        result['meshes']={}
        for n,o,col in m['parts']:
            cq.exporters.export(o,str(root/'STEP'/f'{n}.step'))
            pr=m['rotate'](o,(1,0,0),-90) if n=='01_WallMount' else o
            bb=pr.BoundingBox(); pr=m['shift'](pr,(-bb.xmin,-bb.ymin,-bb.zmin)); path=root/'STL'/f'{n}.stl'
            cq.exporters.export(pr,str(path),tolerance=.035,angularTolerance=.12)
            mesh=trimesh.load_mesh(path); info=dict(watertight=bool(mesh.is_watertight), components=len(mesh.split(only_watertight=False)),volume_mm3=float(mesh.volume))
            assert info['watertight'] and info['components']==1 and info['volume_mm3']>0,(n,info)
            result['meshes'][n]=info
        for filename,items in [('00_Assembly',m['assembled']+m['refs']),('00_Exterior',m['assembled']),('00_PCB_reference',m['refs_local'])]:
            ass=cq.Assembly(name=filename)
            for n,o,col in items: ass.add(o,name=n,color=cq.Color(*col))
            path=root/'STEP'/f'{filename}.step'
            ass.save(str(path)); relabel(path)
        (root/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(f"PASS: {len(m['checks'])} geometric checks; socket ceiling gap {m['stem_gap']:.3f} mm (estimate, interface unverified)")
if __name__=='__main__': main()
