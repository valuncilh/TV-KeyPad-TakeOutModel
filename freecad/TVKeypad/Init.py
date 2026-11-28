# FreeCAD user module startup; restores importability of FeaturePython proxies.
import os, sys
import FreeCAD as App
_here=os.path.join(App.getUserAppDataDir(),'Mod','TVKeypad')
if _here not in sys.path: sys.path.insert(0,_here)
import tv_keypad_document
