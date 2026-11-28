# -*- coding: utf-8 -*-
# Stable internal names and filenames remain English; visible labels are Russian.
LABELS={'01_WallMount':'01 — Настенный вынос','WallMount':'01 — Настенный вынос','02_Housing':'02 — Корпус','Housing':'02 — Корпус','03_Cover':'03 — Защитная крышка','Cover':'03 — Защитная крышка','PCB_ESTIMATE':'Печатная плата (оценка)','USB_ESTIMATE':'Разъём USB-C (оценка)'}
for i,(n,ru) in enumerate(zip(('Left','Up','Down','Right'),('Влево','Вверх','Вниз','Вправо')),4):
    LABELS[n]=LABELS['Keycap_'+n]=f'{i:02d} — Клавиша «{ru}» (заготовка)'
for i in range(1,5):
    LABELS[f'Switch_{i}']=f'Переключатель {i} (оценка)'
    LABELS[f'Stem_{i}']=f'Шток {i} (оценка)'
GROUP_LABELS={'MechanicalParts':'Детали для изготовления','Assembly':'Сборка — механические детали','Electronics':'Электроника в сборке (оценка)','ElectronicsLocal':'Электроника отдельно (оценка)','Parameters':'Параметры — изменять столбец B','GeometryEngine':'Геометрия и проверка'}
ROOT_LABEL='Настенная клавиатура — R8'
def apply_labels(doc):
    doc.Label=ROOT_LABEL
    for name,label in GROUP_LABELS.items():
        ob=doc.getObject(name)
        if ob: ob.Label=label
    for name in ('MechanicalParts','Assembly','Electronics','ElectronicsLocal'):
        g=doc.getObject(name)
        if g:
            for ob in g.Group:
                key=ob.Name[len(name)+1:]
                ob.Label=LABELS.get(key,key)
