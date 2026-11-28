#!/usr/bin/env python3
"""Change STEP product/occurrence labels only (ISO 10303-21 Unicode escape)."""
import sys,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'freecad/TVKeypad'))
from tv_keypad_labels import LABELS
NAMES=dict(LABELS,**{'00_Assembly':'Сборка с электроникой (оценка)','00_Exterior':'Сборка механическая','00_PCB_reference':'Электроника (оценка)'})
def relabel(path):
    text=path.read_text(encoding='ascii')
    def sub(m):
        name=m.group(1)
        return "'\\X2\\"+NAMES[name].encode('utf-16-be').hex().upper()+"\\X0\\'" if name in NAMES else m.group(0)
    path.write_text(re.sub(r"'([A-Za-z0-9_]+)'",sub,text),encoding='ascii')
if __name__=='__main__':
    for f in (ROOT/'models/STEP').glob('00_*.step'): relabel(f)
