#!/usr/bin/env python3
"""Nominal R9 vector drawings; geometry projected with OCCT HLR. Dimensions in mm.
Regenerate only after reviewing dimension layout for changed parameters."""
import sys, math, json, html, subprocess
from pathlib import Path
import cadquery as cq
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir
from OCP.HLRBRep import HLRBRep_Algo,HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.BRepLib import BRepLib
from cadquery.occ_impl.exporters.svg import makeSVGedge
import cairosvg
from pypdf import PdfWriter
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'freecad/TVKeypad'))
from tv_keypad_geometry import build
M=build(backend='cadquery'); P=M['params']; O={k:v for k,v,c in M['parts']}; A={k:v for k,v,c in M['assembled']}; R={k:v for k,v,c in M['refs']}; OUT=ROOT/'drawings'; OUT.mkdir(exist_ok=True)
W,H=420,297
FONT='GOSTRUS'
# GTRS_RtpA.ttf: 1303 font units cap height, 2048 units per em.
CAP_RATIO=1303/2048
if FONT not in subprocess.check_output(['fc-match','-f','%{family}',FONT],text=True):
 raise RuntimeError('Install GTRS_RtpA.ttf (GOSTRUS type A) locally before regenerating drawings')

def num(v): return f'{v:.2f}'.rstrip('0').rstrip('.').replace('.',',')
def esc(s): return html.escape(str(s))
class Sheet:
 def __init__(self,id,title,scale='1:1',material='—',sheet_no=1,sheets=1):
  self.id=id;self.title=title;self.scale=scale;self.material=material;self.sheet_no=sheet_no;self.sheets=sheets;self.base=[];self.geom=[];self.notes=[];self.views=[];self.target=self.base
  self.rect(20,5,395,287,.5)
  self.footer()
  self.text(25,12,'R9 — размеры в мм',3)
 def line(self,x,y,x2,y2,w=.25,dash=None):
  self.target.append(f'<path d="M{x:.4f},{y:.4f} L{x2:.4f},{y2:.4f}" stroke="black" stroke-width="{w}" fill="none"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
 def rect(self,x,y,w,h,sw=.25):self.target.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="black" stroke-width="{sw}"/>')
 def text(self,x,y,t,size=3.5,anchor='start',rotate=0):
  # Size is selected by actual capital height, not the SVG em size.
  h=2.5 if size<3.4 else 3.5 if size<4.8 else 5
  size=h/CAP_RATIO
  self.target.append(f'<text x="{x:.4f}" y="{y:.4f}" text-anchor="{anchor}" font-size="{size}"'+(f' transform="rotate({rotate} {x} {y})"' if rotate else '')+f'>{esc(t)}</text>')
 def footer(self):
  # Informal reference sheet, deliberately no ESKD title block or signatures.
  self.line(20,267,415,267,.5)
  self.text(25,278,self.title.replace('|',' — '),5)
  self.text(25,286,'Номинальная геометрия R9. Справочный чертёж.',3.5)
  if self.material!='—':self.text(250,286,'Материал (рек.): '+self.material,3.5,'middle')
  self.text(410,278,self.id,5,'end')
  self.text(410,286,f'Масштаб {self.scale}   А3   Лист {self.sheet_no}/{self.sheets}',3.5,'end')
 def arrow(self,x,y,dx,dy,length=2.8):
  norm=math.hypot(dx,dy); dx/=norm;dy/=norm;px=-dy;py=dx
  self.target.append(f'<path d="M{x},{y} L{x+dx*length+px*.6},{y+dy*length+py*.6} L{x+dx*length-px*.6},{y+dy*length-py*.6} Z" fill="black"/>')
 def hdim(self,p,q,y,label=None):
  x1,y1=p;x2,y2=q
  if x1>x2:x1,x2,y1,y2=x2,x1,y2,y1
  for x,yy in [(x1,y1),(x2,y2)]:self.line(x,yy,x,y+(-2 if y<yy else 2),.2)
  self.line(x1,y,x2,y);
  if x2-x1<8:self.line(x1-4,y,x2+4,y);self.arrow(x1,y,-1,0);self.arrow(x2,y,1,0)
  else:self.arrow(x1,y,1,0);self.arrow(x2,y,-1,0)
  self.text((x1+x2)/2,y-1.4,label or '',3.4,'middle')
 def vdim(self,p,q,x,label):
  x1,y1=p;x2,y2=q
  if y1>y2:x1,x2,y1,y2=x2,x1,y2,y1
  for xx,y in [(x1,y1),(x2,y2)]:self.line(xx,y,x+(-2 if x<xx else 2),y,.2)
  self.line(x,y1,x,y2);
  if y2-y1<8:self.line(x,y1-4,x,y2+4);self.arrow(x,y1,0,-1);self.arrow(x,y2,0,1)
  else:self.arrow(x,y1,0,1);self.arrow(x,y2,0,-1)
  self.text(x-1.4,(y1+y2)/2,label,3.4,'middle',-90)
 def center(self,x,y,r=4):self.line(x-r,y,x+r,y,.18,'4 1 1 1');self.line(x,y-r,x,y+r,.18,'4 1 1 1')
 def lead(self,p,q,text,side=1):
  self.line(*p,*q);self.arrow(*p,q[0]-p[0],q[1]-p[1],2.3)
  x,y=q;self.line(x,y,x+side*max(12,len(text)*1.7),y);self.text(x+side*1,y-1,text,3.2,'start' if side==1 else 'end')
 def cutline(self,p,q,label='А',vertical=True,flip=False):
  # thick ends and arrows, not across view interior
  x,y=p;u,v=q
  if vertical:
   for xx,yy,sg in [(x,y,-1),(u,v,1)]:self.line(xx,yy,xx,yy+sg*7,.65);self.line(xx+(-7 if flip else 7),yy+sg*4,xx,yy+sg*4,.4);self.arrow(xx,yy+sg*4,-1 if flip else 1,0);self.text(xx+(-8 if flip else 8),yy+sg*4-1,label,4,'end' if flip else 'start')
  else:
   for xx,yy,sg in [(x,y,-1),(u,v,1)]:self.line(xx,yy,xx+sg*7,yy,.65);self.line(xx+sg*4,yy+7,xx+sg*4,yy,.4);self.arrow(xx+sg*4,yy,0,1);self.text(xx+sg*4,yy+12,label,4,'middle')
 def note(self,x,y,lines,step=5):
  for i,t in enumerate(lines):self.text(x,y+i*step,t,3.2)
 def table(self,x,y,widths,rows,step=6):
  self.rect(x,y,sum(widths),len(rows)*step,.35)
  for i,row in enumerate(rows):
   if i:self.line(x,y+i*step,x+sum(widths),y+i*step,.2)
   off=0
   for j,(w,t) in enumerate(zip(widths,row)):
    if i==0 and j:self.line(x+off,y,x+off,y+len(rows)*step,.25)
    self.text(x+off+2,y+i*step+4.2,t,2.9);off+=w
 def view(self,shape,origin,direction,xdir,scale=1,hidden=False,section=None,source=None,name='',record=True):
  # Explicit projector axes: u=xdir, v=direction cross xdir.
  d=cq.Vector(*direction).normalized();u=cq.Vector(*xdir).normalized();v=d.cross(u); ox,oy=origin
  def mappt(p):
   a=cq.Vector(*p) if not isinstance(p,cq.Vector) else p
   return (ox+a.dot(u)*scale,oy-a.dot(v)*scale)
  if section:
   axis,cut=section; coords=[-1000]*3;coords[axis]=cut; dims=[2000]*3;dims[axis]=1000-cut
   # view camera is negative on section axis, retain positive half
   shape=shape.intersect(cq.Solid.makeBox(*dims,cq.Vector(*coords)))
   assert shape.Volume()>0
   for si,face in ((i,f) for i,solid in enumerate(shape.Solids()) for f in solid.Faces()):
    if abs(face.Center().toTuple()[axis]-cut)<1e-5 and abs(face.normalAt().toTuple()[axis])>.999:
     # planar wire samples ordered by connected edges; hatch fill even-odd.
     paths=[]
     for wire in face.Wires():
      pts=[]
      for e in wire.Edges():
       p,_=e.sample(.035); a=[mappt(q) for q in p]
       if not a:continue
       if pts and math.dist(pts[-1],a[-1])<math.dist(pts[-1],a[0]):a.reverse()
       pts.extend(a)
      if pts:paths.append('M'+' L'.join(f'{x:.4f},{y:.4f}' for x,y in pts)+' Z')
     self.geom.append(f'<path d="{" ".join(paths)}" fill="url(#hatch{si%2})" fill-rule="evenodd" stroke="none"/>')
  algo=HLRBRep_Algo();algo.Add(shape.wrapped);algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(),gp_Dir(*direction),gp_Dir(*xdir))));algo.Update();algo.Hide();h=HLRBRep_HLRToShape(algo)
  vis=[];hid=[];b=[]
  for f,dst in [(h.VCompound,vis),(h.OutLineVCompound,vis),(h.HCompound,hid),(h.OutLineHCompound,hid)]:
   o=f()
   if not o.IsNull():
    BRepLib.BuildCurves3d_s(o,1e-6);sh=cq.Shape(o); b.append(sh)
    dst.extend(makeSVGedge(e) for e in sh.Edges())
  bb=cq.Compound.makeCompound(b).BoundingBox()
  self.geom.append(f'<g transform="translate({ox},{oy}) scale({scale},{-scale})" fill="none" stroke="black">')
  if hidden:self.geom.extend(f'<path d="{p}" stroke-width="{.18/scale}" stroke-dasharray="{2/scale} {1.2/scale}"/>' for p in hid)
  self.geom.extend(f'<path d="{p}" stroke-width="{.5/scale}"/>' for p in vis);self.geom.append('</g>')
  bounds=(ox+bb.xmin*scale,oy-bb.ymax*scale,ox+bb.xmax*scale,oy-bb.ymin*scale)
  if source and record:self.views.append(dict(name=name,source=source,direction=direction,xdir=xdir,scale=scale,x=(bounds[0]+bounds[2])/2,y=(bounds[1]+bounds[3])/2,section=section))
  return mappt,bounds
 def save(self,file):
  # Printable original: real HLR geometry plus dimension graphics.
  head=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:freecad="http://www.freecadweb.org/wiki/index.php?title=Svg_Namespace" width="420mm" height="297mm" viewBox="0 0 420 297"><defs><pattern id="hatch0" width="3" height="3" patternUnits="userSpaceOnUse"><path d="M-1,1 L1,-1 M0,3 L3,0 M2,4 L4,2" stroke="black" stroke-width=".18"/></pattern><pattern id="hatch1" width="3" height="3" patternUnits="userSpaceOnUse"><path d="M-1,2 L1,4 M0,0 L3,3 M2,-1 L4,1" stroke="black" stroke-width=".18"/></pattern></defs><g font-family="GOSTRUS" fill="black">'
  selfpath=OUT/(file+'.svg'); selfpath.write_text(head+''.join(self.base+self.geom+self.notes)+'</g></svg>',encoding='utf-8');cairosvg.svg2pdf(url=str(selfpath),write_to=str(OUT/(file+'.pdf')))
  # Native TechDraw background: frame, reference footer; dimension annotations stay in PDF/SVG.
  t=ROOT/'cad/templates'/(file+'.svg');t.write_text(head+''.join(self.base)+'</g></svg>',encoding='utf-8')
  return dict(file=file,id=self.id,title=self.title.replace('|',' — '),views=self.views)

def compound(items):return cq.Compound.makeCompound(list(items))
# Drawing 1: assembly (no invented fasteners; numbered references to actual items).
s=Sheet('TVK.00.000 СБ','Клавиатура настенная|Сборочный чертёж',sheet_no=1,sheets=2);s.target=s.notes
front,fb=s.view(compound(A.values()),(44,80),(0,-1,0),(1,0,0),source='assembly',name='Вид спереди')
side,sb=s.view(compound(A.values()),(208,80),(-1,0,0),(0,-1,0),source='assembly',name='Вид слева')
iso,ib=s.view(compound(A.values()),(91,155),(1,-1,1),(1,1,0),.5,source='assembly',name='Аксонометрия (1:2)')
s.hdim((44,fb[1]),(152,fb[1]),24,'108')
s.hdim((208,sb[3]),side(M['pos'](54,22.5,30.5)),26,'115*');s.line(208,33,208,sb[3]+3,.2,'6 2 1 2');s.text(210,36,'Стена',3)
# Actual geometry references for item leaders; no invented screw geometry.
s.lead(front(M['pos'](0,22.5,5)),(37,90),'2',-1)
s.lead(front(M['pos'](108,22.5,20)),(166,59),'3')
zc0=M['pos'](54,22.5,0)[2]-(M['tube_length']*math.cos(math.radians(P['tube_rise']))+P['wall_t'])*math.tan(math.radians(P['tube_rise']))
s.lead(front((92,0,zc0)),(164,125),'1')
for i,n in enumerate(['Left','Up','Down','Right'],4):
 x=22.3+21.1*(i-4);pt=front(M['pos'](x,22.5,30.5));s.lead(pt,(pt[0]+5,34),str(i))
s.text((ib[0]+ib[2])/2,ib[3]+5,'Аксонометрия (1:2)',3.5,'middle')
pa=side(M['pos'](54,0,25.5)); ang=math.radians(P['angle']); rr=24
s.line(pa[0],pa[1],pa[0]+32,pa[1],.2);s.line(pa[0],pa[1],pa[0]+32*math.cos(ang),pa[1]+32*math.sin(ang),.2)
s.notes.append(f'<path d="M{pa[0]+rr},{pa[1]} A{rr},{rr} 0 0 1 {pa[0]+rr*math.cos(ang)},{pa[1]+rr*math.sin(ang)}" stroke="black" stroke-width=".25" fill="none"/>')
s.arrow(pa[0]+rr,pa[1],0,1,2.4);s.arrow(pa[0]+rr*math.cos(ang),pa[1]+rr*math.sin(ang),math.sin(ang),-math.cos(ang),2.4);s.text(pa[0]+29,pa[1]+8,'25°',3.5)

s.note(27,218,['1. Винтовые соединения: 2 к стене, 2 корпус–вынос, 4 крышка–корпус.','2. Плата и переключатели — справочные модели, крепёж не смоделирован.','3. * Размер до центра рабочей поверхности клавиш. Наклон панели 25°.','4. Перед монтажом проверить прочность, размеры платы и посадки.'])
s.table(204,153,[12,124,12,54],[['Поз.','Наименование','Кол.','Примечание'],['1','Настенный вынос','1','TVK.00.001'],['2','Корпус','1','TVK.00.002'],['3','Защитная крышка','1','TVK.00.003'],['4','Клавиша «Влево»','1','TVK.00.004-01'],['5','Клавиша «Вверх»','1','TVK.00.004-02'],['6','Клавиша «Вниз»','1','TVK.00.004-03'],['7','Клавиша «Вправо»','1','TVK.00.004-04'],['—','Плата с переключателями','1','Покупное изделие']])
files=[s.save('00_Assembly')]
# Additional assembly section: first key and PCB, housing in actual assembled coordinates.
s=Sheet('TVK.00.000 СБ','Клавиатура настенная|Сборочный чертёж','1:1',sheet_no=2,sheets=2);s.target=s.notes
keyboard=compound([A[k] for k in ('Housing','Cover','Left','Up','Down','Right')]+[R[k] for k in ('PCB_ESTIMATE','USB_ESTIMATE','Switch_1','Stem_1')])
f,fb=s.view(keyboard,(43,91),(0,-1,0),(1,0,0),source='keyboard',name='Вид спереди')
sec,b=s.view(keyboard,(72,115),(-1,0,0),(0,-1,0),2,section=(0,22.3),source='keyboard',name='А-А (2:1)')
x=f(M['pos'](22.3,22.5,0))[0];s.cutline((x,fb[1]-1),(x,fb[3]+1),vertical=True,flip=True)
s.text(96,39,'Разрез через первую клавишу',3.5,'middle');s.text(280,22,'А-А (2:1)',4,'middle')
# Points on cut edges (same coordinate system as model).
for local,q,txt in [((22.3,22.5,30.5),(340,32),'Клавиша'),((22.3,1.3,20),(348,80),'Крышка'),((22.3,1.3,8),(348,110),'Корпус'),((22.3,22.5,8.1),(205,110),'Плата (оценка)'),((22.3,22.5,16),(205,55),'Переключатель')]:
 p=sec(M['pos'](*local)); s.lead(p,q,txt,1 if q[0]>p[0] else -1)
s.note(28,172,['1. Удержание кейкапа обеспечивается наклонными боковыми стенками и окном крышки.','2. Плата 96 × 30 × 1,6 и переключатель показаны условно.','3. Номинальный ход 4; гнездо MX выполнено, геометрия штока справочная.','4. Просвет направляющей переключателя принят условно; нужна пробная посадка.'])
files.append(s.save('00_Assembly_section'))
# mount: wall view and full longitudinal section.
s=Sheet('TVK.00.001','Настенный вынос','1:1','PETG / ASA*');s.target=s.notes
mount=O['01_WallMount']; zc=M['pos'](54,22.5,0)[2]-(M['tube_length']*math.cos(math.radians(P['tube_rise']))+P['wall_t'])*math.tan(math.radians(P['tube_rise']))
f,bb=s.view(mount,(155,53),(0,1,0),(-1,0,0),source='part:01_WallMount',name='Со стороны стены')  # rear view

sec,b=s.view(mount,(230,68),(-1,0,0),(0,-1,0),section=(0,54),source='part:01_WallMount',name='А-А')
s.hdim(f((16,0,zc-24)),f((92,0,zc-24)),135,'76');s.vdim(f((16,0,zc-24)),f((16,0,zc+24)),158,'48');s.hdim(f((25,0,zc)),f((83,0,zc)),29,'58');
for x in (25,83):s.center(*f((x,0,zc)),5)
s.lead(f((83,0,zc+2.6)),(42,100),'2 отв. ⌀5,2',-1)
s.cutline((f((54,0,zc))[0],bb[1]-1),(f((54,0,zc))[0],bb[3]+1))
s.text(278,26,'А-А',4,'middle');s.text(100,17,'Со стороны стены',3.5,'middle')
s.note(229,156,['⌀36 у стены; ⌀28 в центре торца.','Стенка трубы 3,5 (радиальная).','Угол оси трубы к горизонтали 20°.','Толщина закрытого торца 8.','Длина по оси от фланца до центра торца: '+num(M['tube_length'])+'.'])
s.hdim(sec((54,0,zc-24)),sec((54,-6,zc-24)),139,'6')
s.note(27,190,['1. 2 отверстия под настенные винты ⌀5,2; выборки ⌀10,5 глубиной 2,5.','2. На наклонном торце 2 глухих отверстия ⌀2,5, глубина 6, шаг 17.','3. Торец сопрягается с плоскостью дна корпуса; наклон панели 25°.','4. Радиусы фланца R7. * Материал предварительный, прочность не испытана.'])
files.append(s.save('01_WallMount'))
# housing
s=Sheet('TVK.00.002','Корпус','1:1','PETG*');s.target=s.notes
body=O['02_Housing'];f,fb=s.view(body,(47,61),(0,-1,0),(1,0,0),source='part:02_Housing',name='Вид спереди');t,tb=s.view(body,(47,153),(0,0,1),(1,0,0),source='part:02_Housing',name='Вид сверху');sec,bb=s.view(body,(237,71),(0,-1,0),(1,0,0),section=(1,22.5),source='part:02_Housing',name='А-А');
s.hdim(f((0,0,0)),f((108,0,0)),29,'108');s.vdim(f((108,0,0)),f((108,0,13.5)),169,'13,5');s.hdim(f((25.1,0,3.5)),f((40.1,0,3.5)),82,'15');s.vdim(f((40.1,0,3.5)),f((40.1,0,11)),99,'7,5');s.hdim(f((0,0,0)),f((32.6,0,3.5)),94,'32,6');s.line(*f((32.6,0,0)),*f((32.6,0,13.5)),.18,'4 1 1 1');s.vdim(t((108,0,0)),t((108,45,0)),170,'45')
for x in (4.5,103.5):
 for y in (4.5,40.5):s.center(*t((x,y,0)),4)
for i in range(1,5):s.center(*t((P[f'p{i}x'],P[f'p{i}y'],0)),3.5)
for x in (45.5,62.5):s.center(*t((x,22.5,0)),4)
s.hdim(t((45.5,22.5,0)),t((62.5,22.5,0)),164,'17');s.cutline((46,130.5),(156,130.5),vertical=False);s.text(291,42,'А-А',4,'middle')
s.vdim(sec((0,0,0)),sec((0,0,3)),227,'3');s.lead(t((4.5,4.5,0)),(25,180),'4 отв. ⌀2,5');s.lead(t((98.5,10.1,0)),(178,185),'4 отв. ⌀1,7')
s.table(221,100,[16,28,28,113],[['Поз.','X','Y','Отверстия стоек PCB'],*[[str(i),num(P[f'p{i}x']),num(P[f'p{i}y']),'⌀1,7; стойка ⌀5'] for i in range(1,5)]])
s.note(222,142,['Начало координат X/Y — левый нижний угол вида сверху.','4 стойки крышки: X = 4,5 и 103,5; Y = 4,5 и 40,5.','⌀6,2 стойки; ⌀2,5 глубина 6.','Стойки PCB: верхняя плоскость Z = 6,5.','2 отв. ⌀3,3 на X = 45,5 и 62,5; Y = 22,5.','Зенковки ⌀6,3 глубина 1,7 с внутренней стороны.','Стенка 2,6; углы R3. Вырез USB от Z = 3,5.'])
s.note(27,218,['1. * Материал предварительный. Отверстия под винты калибровать по способу печати.','2. Координаты PCB восстановлены из STL; соответствие реальной плате не подтверждено.'])
files.append(s.save('02_Housing'))
# cover
s=Sheet('TVK.00.003','Защитная крышка','1:1','PETG*');s.target=s.notes
cover=O['03_Cover'];f,fb=s.view(cover,(47,71),(0,-1,0),(1,0,0),source='part:03_Cover',name='Вид спереди');t,tb=s.view(cover,(47,157),(0,0,1),(1,0,0),source='part:03_Cover',name='Вид сверху');sec,b=s.view(cover,(238,82),(0,-1,0),(1,0,0),section=(1,22.5),source='part:03_Cover',name='А-А')
s.hdim(f((0,0,13.5)),f((108,0,13.5)),27,'108');s.vdim(f((108,0,13.5)),f((108,0,25.5)),168,'12');s.vdim(t((108,0,0)),t((108,45,0)),168,'45');
for x in (4.5,103.5):
 for y in (4.5,40.5):s.center(*t((x,y,0)),4)
for i in range(4):
 x=22.3+21.1*i;s.center(*t((x,22.5,0)),6)
 if i<3:s.hdim(t((x,22.5,0)),t((x+21.1,22.5,0)),101,'21,1')
x=22.3;aw,al=P['opening_w'],P['opening_l'];s.hdim(t((x-aw/2,22.5,0)),t((x+aw/2,22.5,0)),170,num(aw));s.vdim(t((x-aw/2,22.5-al/2,0)),t((x-aw/2,22.5+al/2,0)),34,num(al));s.hdim(t((0,0,0)),t((22.3,22.5,0)),184,'22,3');s.cutline((46,134.5),(156,134.5),vertical=False);s.text(292,41,'А-А',4,'middle');s.vdim(sec((0,0,24)),sec((0,0,25.5)),226,'1,5');
s.note(222,110,['4 окна '+num(aw)+' × '+num(al)+', углы R0,6.','Центры окон Y = 22,5; X = 22,3 + 21,1·i; i = 0…3.','4 отв. ⌀3,3; выборки ⌀6,2 глубина 1.','Центры винтов: X = 4,5 и 103,5; Y = 4,5 и 40,5.','Стенка 2,6; углы корпуса R3; стойки ⌀6,2.','Толщина удерживающей перемычки 1,5.'])
s.note(27,216,['1. * Материал предварительный. Крышка препятствует прямому извлечению кейкапов.','2. Проверить свободный ход и монтаж клавиш до установки на стену.'])
files.append(s.save('03_Cover'))
# caps
s=Sheet('TVK.00.004','Клавиши — вариант MX','2:1','PETG*');s.target=s.notes
cap=O['Keycap_Right'];f,fb=s.view(cap,(65,78),(0,-1,0),(1,0,0),2,source='part:Keycap_Right',name='Вид спереди');t,tb=s.view(cap,(65,141),(0,0,1),(1,0,0),2,source='part:Keycap_Right',name='Вид сверху');sec,bb=s.view(cap,(310,90),(0,-1,0),(1,0,0),4,section=(1,0),source='part:Keycap_Right',name='А-А (4:1)')
s.hdim(f((-9,0,0)),f((9,0,0)),89,'18');s.hdim(f((-6.5,0,11)),f((6.5,0,11)),44,'13');s.vdim(f((9,0,0)),f((6.5,0,11)),97,'11');s.vdim(t((0,-9,0)),t((0,9,0)),96,'18');s.vdim(t((6.5,-7,0)),t((6.5,7,0)),35,'14');s.cutline((46,141),(84,141),vertical=False);s.text(310,32,'А-А (4:1)',4,'middle');s.hdim(sec((-3.1,0,.4)),sec((3.1,0,.4)),104,'⌀6,2');s.vdim(sec((0,0,.4)),sec((0,0,3.8)),362,'3,4');s.lead(sec((3.1,0,2)),(353,119),'Гнездо MX',-1)
for i,(n,ru) in enumerate(zip(('Left','Up','Down','Right'),('Влево','Вверх','Вниз','Вправо'))):
 x=55+52*i;s.view(O['Keycap_'+n],(x,194),(0,0,1),(1,0,0),2,source='part:Keycap_'+n,name=ru);s.text(x,217,f'-0{i+1}  {ru}',3.3,'middle')
s.note(114,55,['Габарит основания 18 × 18.','Верхняя площадка 13 × 14.','Стенка 1; верх до выборок 2,5.','Гравировка 0,5; вогнутость 0,65.','Углы R0,8; скос прямолинейный.'])
bot,_=s.view(cap,(310,229),(0,0,-1),(1,0,0),2.5,source='part:Keycap_Right',name='Вид снизу (2,5:1)');s.text(310,197,'Вид снизу (2,5:1)',3.5,'middle')
s.note(254,150,['Крест: размах 4,15; паз 1,27.','Глубина 3,4; вход +0,2 на размер.','Выступ от верха 10,6.','* Материал предварительный.','Нужна пробная посадка на реальный шток.'])
files.append(s.save('04_Keycaps'))
writer=PdfWriter()
for f in files:writer.append(str(OUT/(f['file']+'.pdf')))
with (OUT/'TVK_Drawings.pdf').open('wb') as f:writer.write(f)
(ROOT/'cad/templates/views.json').write_text(json.dumps(files,ensure_ascii=False,indent=2),encoding='utf-8')
print('Generated',len(files),'A3 sheets')
