# Optional CadQuery/matplotlib preview; runs generator, no FreeCAD required.
import sys, pathlib, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
root=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'freecad/TVKeypad'))
from tv_keypad_geometry import build
M=build(backend='cadquery')
parts=M['assembled']; refs=M['refs']; local=M['parts']; shift=M['shift']; P=M['params']; pose=M['pose']; pos=M['pos']
fig=plt.figure(figsize=(13,8),facecolor='#f4f5f7'); gs=fig.add_gridspec(2,2,width_ratios=[1.2,1],height_ratios=[1,1],wspace=.06,hspace=.14,left=.035,right=.975,top=.87,bottom=.06)
def render(ax, items, view, center=None):
    view=np.array(view,dtype=float); view/=np.linalg.norm(view)
    right=np.cross([0,0,1],view); right/=np.linalg.norm(right); up=np.cross(view,right)
    polys=[]; colors=[]; depths=[]
    light=np.array([-.4,-.65,1.]); light/=np.linalg.norm(light)
    for name,o,color in items:
        verts,faces=o.tessellate(.10); v=np.array([q.toTuple() for q in verts]); f=np.asarray(faces); tri=v[f]
        norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-9)
        visible=norm@view>0
        tri=tri[visible]; norm=norm[visible]
        xy=np.stack([tri@right,tri@up],axis=-1)
        sh=.68+.30*np.maximum(0,norm@light)+.08*np.maximum(0,norm@view)
        col=np.clip(np.asarray(color)*sh[:,None]+.09,0,1)
        polys.extend(xy); colors.extend(col); depths.extend(tri.mean(axis=1)@view)
    order=np.argsort(depths); arr=np.asarray(polys)[order]; colors=np.asarray(colors)[order]
    coll=PolyCollection(arr,facecolors=colors,edgecolors="face",linewidths=.10,antialiased=False); ax.add_collection(coll); ax.autoscale_view(); ax.set_aspect('equal'); ax.axis('off'); ax.margins(.08)

ax=fig.add_subplot(gs[:,0]); side=fig.add_subplot(gs[0,1]); ex=fig.add_subplot(gs[1,1]);
render(ax,parts,(1,-1.65,1.6)); ax.set_title('01  •  Сборка',loc='left',fontsize=13,fontweight='bold')
render(side,parts,(-1,0,0)); side.set_title('02  •  Вынос и наклон 25°',loc='left',fontsize=12,fontweight='bold')
# Exploded view: local tray/board/cover/caps, bracket separate in assembly.
items=[('Housing',local[1][1],local[1][2]),('Cover',shift(local[2][1],(0,0,24)),local[2][2])]
for n,o,col in M['refs_local']:
    items.append((n,shift(o,(0,0,12)),col))
for i,(n,o,col) in enumerate(local[3:]): items.append((n,shift(o,(P['key_x0']+i*P['pitch'],P['key_y'],P['cap_z']+43)),col))
render(ex,items,(1,-1.7,1.8)); ex.set_title('03  •  Корпус, оценочная PCB и крышка',loc='left',fontsize=12,fontweight='bold')
fig.text(.04,.955,'TV KEYPAD  /  R9',fontsize=23,fontweight='bold',color='#252c34'); fig.text(.04,.918,'Три детали корпуса  •  два настенных винта  •  удерживаемые клавиши',fontsize=11,color='#536171')
fig.text(.04,.022,'Предварительная геометрия; PCB и посадка штока не измерены. Не является фотографией готового изделия.',fontsize=9,color='#536171')
fig.savefig(root/'docs'/'preview.png',dpi=150,bbox_inches='tight',facecolor=fig.get_facecolor())

fig2, axes=plt.subplots(1,3,figsize=(13,4.6),facecolor='#f4f5f7')
for ax2, view2, title2 in zip(axes,[(1,-1.25,1.3),(-1,0,0),(0,-.3,1)],['Изометрия','Вид сбоку','Вид сверху']):
    render(ax2,[parts[0]],view2); ax2.set_title(title2,fontsize=12,fontweight='bold')
fig2.suptitle('R9 / Прямой трубчатый вынос',fontsize=20,fontweight='bold',color='#252c34')
fig2.text(.5,.04,'Одна деталь • два винта к стене • два винта к корпусу',ha='center',fontsize=10,color='#536171')
fig2.tight_layout(rect=(0,.08,1,.90)); fig2.savefig(root/'docs'/'wall_mount.png',dpi=150,facecolor=fig2.get_facecolor())

# Real CAD cut through one key; thin slice for a clean section view.
fig3, ax3=plt.subplots(figsize=(8,5),facecolor='#f4f5f7')
x=P['key_x0']
slab=M['box'](x-.08,-2,-5,.16,P['W']+4,50)
section=[]
for n,o,col in [local[1],local[2]]+M['refs_local']+[('Keycap section',shift(local[3][1],(x,P['key_y'],P['cap_z'])),local[3][2])]:
    q=o.intersect(slab)
    if q.Volume()>1e-5: section.append((n,q,col))
render(ax3,section,(1,0,0)); ax3.set_title('R9 / CAD-разрез через первую клавишу',fontsize=16,fontweight='bold')
fig3.text(.5,.055,'MX-посадка: расчётная модель. Просвет в переключателе и PCB требуют примерки.',ha='center',fontsize=10,color='#536171')
fig3.tight_layout(rect=(0,.10,1,.93)); fig3.savefig(root/'docs'/'cross_section.png',dpi=150,facecolor=fig3.get_facecolor())

fig4, axes4=plt.subplots(1,2,figsize=(12,5.2),facecolor='#f4f5f7')
xc=P['L']/2
slab=M['box'](xc-.08,-220,-150,.16,240,230)
sec=[]
for n,o,col in parts[:3]+refs:
    q=o.intersect(slab)
    if q.Volume()>1e-6: sec.append((n,q,col))
render(axes4[0],sec,(-1,0,0)); axes4[0].set_title('01 / Разрез по оси полой трубы',fontsize=13,fontweight='bold')
# Show the entire oblique end and the countersunk holes on the housing floor.
import math
r=math.radians(P['angle']); move=(0,-24*math.sin(r),24*math.cos(r))
render(axes4[1],[parts[0],('Housing',shift(parts[1][1],move),parts[1][2])],(1,-1.6,2.2)); axes4[1].set_title('02 / Потайные отверстия в дне корпуса',fontsize=13,fontweight='bold')
fig4.suptitle('R9 / Прямое сопряжение трубы с корпусом',fontsize=19,fontweight='bold',color='#252c34')
fig4.text(.5,.035,'Без отдельной площадки; винты устанавливаются изнутри пустого корпуса.',ha='center',fontsize=10,color='#536171')
fig4.tight_layout(rect=(0,.07,1,.90)); fig4.savefig(root/'docs'/'mount_section.png',dpi=150,facecolor=fig4.get_facecolor())
