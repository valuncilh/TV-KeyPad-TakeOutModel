"""FreeCAD document layer: persistent FeaturePython objects, Spreadsheet expressions.
The geometric construction is in tv_keypad_geometry.py and is independent of GUI.
"""
import FreeCAD as App
import Part
from tv_keypad_geometry import SPEC, build
from tv_keypad_labels import apply_labels

DESCRIPTIONS_RU = {'L': 'Длина корпуса (STL)', 'W': 'Ширина корпуса (STL)', 'angle': 'Наклон панели от горизонтали', 'tv_depth': 'Выступ ТВ от стены (оценка)', 'extra': 'Вынос центра клавиш за ТВ', 'wall': 'Толщина стенки корпуса', 'floor': 'Толщина дна', 'corner': 'Радиус наружных углов', 'body_h': 'Высота корпуса до стыка', 'lip_height': 'Высота удерживающей кромки над основанием клавиши', 'roof_t': 'Толщина удерживающей перемычки', 'pcb_l': 'Длина PCB (оценка)', 'pcb_w': 'Ширина PCB (оценка)', 'pcb_t': 'Толщина PCB (оценка)', 'pcb_x': 'Координата X левого края PCB (оценка)', 'pcb_y': 'Координата Y переднего края PCB (оценка)', 'pcb_z': 'Высота нижней поверхности PCB (оценка)', 'pcb_under': 'Высота компонентов под PCB (оценка)', 'pcb_hole': 'Диаметр отверстий PCB (оценка)', 'pcb_pilot': 'Диаметр пилотного отверстия M2 (подобрать)', 'pcb_post': 'Диаметр стойки PCB', 'key_x0': 'X первой клавиши (STL)', 'pitch': 'Шаг переключателей (STL)', 'key_y': 'Y центра переключателя (STL)', 'switch_w': 'Ширина переключателя (оценка)', 'switch_h': 'Высота корпуса переключателя над PCB (оценка)', 'stem_w': 'Ширина штока (не измерена)', 'stem_h': 'Высота штока над корпусом (оценка)', 'usb_x': 'X центра USB (STL)', 'usb_w': 'Ширина выреза для штекера USB', 'usb_z': 'Нижняя координата Z выреза USB', 'usb_h': 'Высота выреза USB', 'usb_conn_w': 'Ширина разъёма USB (оценка)', 'usb_conn_h': 'Высота разъёма USB (оценка)', 'usb_conn_len': 'Длина разъёма USB (оценка)', 'usb_conn_top': 'Верхняя координата Z разъёма USB (оценка)', 'cap_rest_pcb': 'Высота основания клавиши от нижней поверхности PCB', 'cap_h': 'Высота кейкапа', 'cap_base_w': 'Ширина основания кейкапа', 'cap_base_l': 'Длина основания кейкапа', 'cap_top_w': 'Ширина верхней поверхности', 'cap_top_l': 'Длина верхней поверхности', 'key_clearance': 'Зазор у кромки на сторону', 'hole_radius': 'Радиус углов окна крышки', 'travel': 'Ход клавиши (оценка)', 'socket_mode': '0 — заготовка; 1 — крест; 2 — прямоугольник; 3 — круг', 'socket_span': 'Габарит посадочного гнезда (не проверен)', 'socket_width': 'Ширина паза гнезда (не проверена)', 'socket_depth': 'Глубина гнезда (не проверена)', 'cap_boss_d': 'Диаметр выступа под шток', 'cap_boss_reach': 'Глубина выступа от верха клавиши', 'cap_wall': 'Толщина стенки кейкапа', 'cap_top_skin': 'Толщина верхней стенки', 'arrow_depth': 'Глубина гравировки стрелки', 'cover_edge': 'Отступ винтов крышки от края', 'cover_boss': 'Диаметр стойки винта крышки', 'cover_pilot': 'Пилотное отверстие M3 (подобрать)', 'cover_clear': 'Проходное отверстие M3', 'cover_head': 'Диаметр выборки под головку', 'cover_head_depth': 'Глубина выборки под головку', 'mount_spacing': 'Шаг двух винтов корпуса', 'mount_pilot': 'Диаметр пилота M3 в торце трубы (подобрать)', 'mount_clear': 'Проходное отверстие M3 в корпусе', 'mount_depth': 'Глубина глухого отверстия в торце', 'mount_head': 'Диаметр потайной головки', 'mount_head_depth': 'Глубина зенковки в дне корпуса', 'wall_t': 'Толщина настенного фланца', 'wall_h': 'Высота настенного фланца', 'wall_width': 'Ширина настенного фланца', 'wall_inset': 'Отступ настенного винта от края', 'wall_screw': 'Диаметр отверстия настенного винта', 'wall_head': 'Диаметр выборки под головку винта', 'wall_head_depth': 'Глубина выборки настенного винта', 'tube_root_d': 'Наружный диаметр трубы у стены', 'tube_tip_d': 'Наружный диаметр трубы у центра дна корпуса', 'tube_wall': 'Радиальная толщина стенки трубы', 'tube_rise': 'Наклон оси трубы от горизонтали', 'tube_end_t': 'Толщина закрытого торца по нормали к дну корпуса', 'p1x': 'X точки крепления PCB 1 (исходный STL)', 'p1y': 'Y точки крепления PCB 1 (исходный STL)', 'p2x': 'X точки крепления PCB 2 (исходный STL)', 'p2y': 'Y точки крепления PCB 2 (исходный STL)', 'p3x': 'X точки крепления PCB 3 (исходный STL)', 'p3y': 'Y точки крепления PCB 3 (исходный STL)', 'p4x': 'X точки крепления PCB 4 (исходный STL)', 'p4y': 'Y точки крепления PCB 4 (исходный STL)'}

GROUPS=(('MechanicalParts','parts'),('Assembly','assembled'),('Electronics','refs'),('ElectronicsLocal','refs_local'))

def key(name): return 'p_'+name

def ordered(m):
    return [entry for _,k in GROUPS for entry in m[k]]

DESCRIPTIONS_RU.update({
 'stem_arm':'Ширина мужского креста (оценка)', 'switch_well_d':'Необходимый просвет вокруг гнезда, диаметр (гипотеза)',
 'switch_well_depth':'Необходимая глубина просвета (гипотеза)', 'cap_dish':'Глубина цилиндрической вогнутости',
 'cap_round':'Радиус углов кейкапа', 'socket_entry':'Расширение входа крестового гнезда',
 'switch_w':'Ширина фланца MX (справочно)', 'switch_h':'Высота корпуса MX над PCB (справочно)',
 'stem_h':'Выступ штока MX над корпусом (справочно)', 'cap_boss_reach':'Глубина выступа от верха: согласовать с высотой штока и гнезда',
})

class BuildProxy:
    """A single dependency node computes all B-reps once per parameter edit."""
    def __init__(self,obj):
        for name,value,desc in SPEC:
            prop=key(name)
            obj.addProperty('App::PropertyFloat',prop,'Параметры',DESCRIPTIONS_RU[name])
            setattr(obj,prop,value)
            obj.setExpression(prop,'Parameters.'+prop)
            obj.setEditorMode(prop,1)
        for prop,typ in [('Status','App::PropertyString'),('Report','App::PropertyStringList'),('KeyDepth','App::PropertyLength'),('StemGapEstimate','App::PropertyLength'),('ArmVolume','App::PropertyVolume')]:
            obj.addProperty(typ,prop,'Validation')
            obj.setEditorMode(prop,1)
        obj.Proxy=self
    def execute(self,obj):
        try:
            m=build({n:getattr(obj,key(n)) for n,_,_ in SPEC},'freecad')
            obj.Shape=Part.makeCompound([o for _,o,_ in ordered(m)])
            obj.KeyDepth=m['key_depth']; obj.StemGapEstimate=m['stem_gap']; obj.ArmVolume=m['wall_volume']
            obj.Report=[f'{len(m["checks"])} sampled checks passed; PCB and stem not measured.',f'Estimated socket ceiling/stem tip gap: {m["stem_gap"]:.3f} mm; interface not verified.','MX socket is a candidate; print a fit test before using. Guide clearance is assumed.']
            obj.Status='OK — nominal geometry only'
        except Exception as exc:
            obj.Shape=Part.Shape()
            obj.Status='ERROR: '+str(exc)
            obj.Report=[obj.Status]
            App.Console.PrintError(obj.Status+'\n')
            raise
    def dumps(self): return None
    def loads(self,state): pass
    def __getstate__(self): return None
    def __setstate__(self,state): pass

class OutputProxy:
    def __init__(self,obj,source,index):
        obj.addProperty('App::PropertyLink','Source','Geometry'); obj.Source=source
        obj.addProperty('App::PropertyInteger','ShapeIndex','Geometry'); obj.ShapeIndex=index
        obj.setEditorMode('Source',1); obj.setEditorMode('ShapeIndex',1)
        obj.Proxy=self
    def execute(self,obj):
        src=obj.Source
        if not src or src.Shape.isNull() or not src.Status.startswith('OK'):
            obj.Shape=Part.Shape(); return
        children=src.Shape.childShapes()
        obj.Shape=children[obj.ShapeIndex].copy()
    def dumps(self): return None
    def loads(self,state): pass
    def __getstate__(self): return None
    def __setstate__(self,state): pass

def create_document():
    doc=App.newDocument('TV_Keypad_R9')
    sheet=doc.addObject('Spreadsheet::Sheet','Parameters')
    sheet.Label='Parameters — edit column B (mm / deg)'
    for c,t in zip('ABC',('Параметр','Значение','Описание / источник')): sheet.set(c+'1',t)
    rows={}
    for i,(name,value,desc) in enumerate(SPEC,2):
        rows[name]=i
        sheet.set('A'+str(i),name); sheet.set('B'+str(i),str(value)); sheet.setAlias('B'+str(i),key(name)); sheet.set('C'+str(i),DESCRIPTIONS_RU[name])
    sheet.setColumnWidth('A',190); sheet.setColumnWidth('B',105); sheet.setColumnWidth('C',440)
    sheet.setBackground('A1:C1',(0.19,0.27,0.36)); sheet.setForeground('A1:C1',(1.,1.,1.))
    sheet.setBackground(f'B2:B{len(SPEC)+1}',(.87,.94,1.))
    def cell(k): return 'B'+str(rows[k])
    start=len(SPEC)+3
    derived=[
        ('Вынос центра клавиш',f'={cell("tv_depth")}+{cell("extra")}','mm'),
        ('Ширина окна',f'={cell("cap_base_w")}+({cell("cap_top_w")}-{cell("cap_base_w")})*{cell("lip_height")}/{cell("cap_h")}+2*{cell("key_clearance")}','mm'),
        ('Длина окна',f'={cell("cap_base_l")}+({cell("cap_top_l")}-{cell("cap_base_l")})*{cell("lip_height")}/{cell("cap_h")}+2*{cell("key_clearance")}','mm'),
        ('Запас под PCB',f'={cell("pcb_z")}-{cell("pcb_under")}-{cell("floor")}','mm'),
        ('Шаг настенных винтов',f'={cell("wall_width")}-2*{cell("wall_inset")}','mm'),
        ('Выступ нажатой клавиши',f'={cell("cap_h")}-{cell("travel")}-{cell("lip_height")}-{cell("roof_t")}','mm')]
    sheet.set('A'+str(start),'РАСЧЁТНЫЕ — формулы')
    for i,(name,expr,desc) in enumerate(derived,start+1):
        sheet.set('A'+str(i),name); sheet.set('B'+str(i),expr); sheet.set('C'+str(i),desc)
    sheet.setBackground(f'B{start+1}:B{start+len(derived)}',(.90,.90,.90))
    doc.recompute()
    master=doc.addObject('Part::FeaturePython','GeometryEngine'); master.Label='Geometry engine / validation'; BuildProxy(master)
    if App.GuiUp: master.ViewObject.Proxy=0
    doc.recompute()
    if master.Shape.isNull() or not master.Status.startswith('OK'): raise RuntimeError(master.Status)
    # Fixed stable schema; order matches geometry.build() and the compound children.
    labels=['01_WallMount','02_Housing','03_Cover','Keycap_Left','Keycap_Up','Keycap_Down','Keycap_Right']
    refs=['PCB_ESTIMATE','USB_ESTIMATE']+['Switch_'+str(i) for i in range(1,5)]+['Stem_'+str(i) for i in range(1,5)]
    names=[labels,['WallMount','Housing','Cover','Left','Up','Down','Right'],refs,refs]
    colors=[[(.32,.35,.40),(.40,.44,.49),(.27,.30,.35)]+[(.12,.14,.17)]*4]*2+[[ (.12,.48,.23),(.65,.68,.73)]+[(.72,.75,.78)]*4+[(.75,.15,.15)]*4]*2
    idx=0
    for (groupname,_), ns, cols in zip(GROUPS,names,colors):
        group=doc.addObject('App::DocumentObjectGroup',groupname)
        for n,col in zip(ns,cols):
            ob=doc.addObject('Part::FeaturePython',groupname+'_'+n); ob.Label=n
            OutputProxy(ob,master,idx); idx+=1; group.addObject(ob)
            if App.GuiUp:
                ob.ViewObject.Proxy=0; ob.ViewObject.ShapeColor=col
                ob.ViewObject.Visibility=groupname=='Assembly'
    doc.recompute()
    if len(master.Shape.childShapes())!=idx: raise RuntimeError('Geometry schema mismatch')
    for groupname,_ in GROUPS:
        for ob in doc.getObject(groupname).Group:
            if ob.Shape.isNull() or not ob.Shape.isValid() or len(ob.Shape.Solids)!=1: raise RuntimeError('Invalid output: '+ob.Label)
            if App.GuiUp: ob.ViewObject.Visibility=groupname=='Assembly'
    if App.GuiUp: master.ViewObject.Visibility=False
    apply_labels(doc)
    return doc
