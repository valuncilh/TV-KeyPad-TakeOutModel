# TV-KeyPad-TakeOutModel

## Общий вид конструкции

| Вид спереди | Вид сбоку |
| :---: | :---: |
| ![Вид спереди](docs/photos/assembly-front.png) | ![Вид сбоку](docs/photos/assembly-side.png) |

## Конструкция

| Деталь | STL | STEP |
|:---:|:---:|:---:|
| Настенный вынос | [STL](models/STL/01_WallMount.stl) | [STEP](models/STEP/01_WallMount.step) |
| Корпус | [STL](models/STL/02_Housing.stl) | [STEP](models/STEP/02_Housing.step) |
| Защитная крышка | [STL](models/STL/03_Cover.stl) | [STEP](models/STEP/03_Cover.step) |


## Клавиши и совместимость

Кейкапы имеют вогнутую рабочую поверхность, скруглённые углы, гравировку стрелок и крестовое посадочное гнездо типа MX.

Для подбора посадки с учётом точности 3D-печати предусмотрены три пробные модели:

| Ширина паза | STL |
|---|---|
| 1,17 мм | [Скачать](models/fit-tests/Keycap_Right_slot_117.stl) |
| 1,27 мм | [Скачать](models/fit-tests/Keycap_Right_slot_127.stl) |
| 1,37 мм | [Скачать](models/fit-tests/Keycap_Right_slot_137.stl) |

Посадка рассчитана на предполагаемые переключатели Outemu Red с креплением типа MX. Перед печатью полного комплекта рекомендуется проверить совместимость на одной пробной клавише.

## Скачать

| Назначение | Файл |
|---|---|
| 3D-печать | [ZIP со всеми STL](models/print-stl.zip) · [отдельные детали](models/STL/) |
| Просмотр корпуса | [STEP](models/STEP/00_Exterior.step) |
| Сборка с электроникой | [STEP](models/STEP/00_Assembly.step) |

Для редактирования скачайте весь репозиторий: **Code → Download ZIP**.

## Как открыть и изменить

1. Для просмотра откройте STEP в FreeCAD.
2. Для редактирования откройте `cad/TV_Keypad.FCMacro` в FreeCAD (Ctrl+O), выберите **Макрос → Выполнить макрос**, подтвердите установку локального модуля и добавление листов TechDraw. Сохраните `cad/TV_Keypad.FCStd`.
3. Откройте таблицу «Параметры — изменять столбец B», измените значения, нажмите F5. Экспорт: `cad/export_from_freecad.FCMacro`.
