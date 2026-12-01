# TV-KeyPad-TakeOutModel

[![Скачать ZIP](https://img.shields.io/badge/%D0%A1%D0%BA%D0%B0%D1%87%D0%B0%D1%82%D1%8C-ZIP-2ea44f?style=for-the-badge&logo=github)](https://github.com/valuncilh/TV-KeyPad-TakeOutModel/archive/refs/heads/main.zip)

## Общий вид конструкции

| Вид спереди | Вид сбоку |
| :---: | :---: |
| ![Вид спереди](docs/photos/assembly-front.png) | ![Вид сбоку](docs/photos/assembly-side.png) |

## Конструкция

| Деталь | STL | STEP |
|:---:|:---:|:---:|
| Настенный вынос | [STL](models/wall_mount/01_WallMount.stl) | [STEP](models/wall_mount/01_WallMount.step) |
| Корпус | [STL](models/housing/02_Housing.stl) | [STEP](models/housing/02_Housing.step) |
| Защитная крышка | [STL](models/housing/03_Cover.stl) | [STEP](models/housing/03_Cover.step) |


## Клавиши и совместимость

Кейкапы имеют вогнутую рабочую поверхность, скруглённые углы, гравировку стрелок и крестовое посадочное гнездо типа MX.

Для подбора посадки с учётом точности 3D-печати предусмотрены три пробные модели:

| Ширина паза | STL |
|---|---|

Посадка рассчитана на предполагаемые переключатели Outemu Red с креплением типа MX. Перед печатью полного комплекта рекомендуется проверить совместимость на одной пробной клавише.

## Скачать

| Деталь | STL для печати | STEP | FreeCAD |
|---|---|---|---|
| Корпус | [STL](models/housing/02_Housing.stl) | [STEP](models/housing/02_Housing.step) | [FCStd — корпус и крышка](models/housing/Housing_and_cover.FCStd) |
| Защитная крышка | [STL](models/housing/03_Cover.stl) | [STEP](models/housing/03_Cover.step) | [FCStd — корпус и крышка](models/housing/Housing_and_cover.FCStd) |
| Настенный вынос | [STL](models/wall_mount/01_WallMount.stl) | [STEP](models/wall_mount/01_WallMount.step) | [FCStd](models/wall_mount/WallMount.FCStd) |
| Клавиши, паз 1,37 мм | [←](models/keycaps/slot_1.37/Keycap_Left.stl) · [↑](models/keycaps/slot_1.37/Keycap_Up.stl) · [↓](models/keycaps/slot_1.37/Keycap_Down.stl) · [→](models/keycaps/slot_1.37/Keycap_Right.stl) | [STEP](models/keycaps/slot_1.37/Keycaps.step) | [FCStd](models/keycaps/slot_1.37/Keycaps.FCStd) |

[Общая сборка STEP](models/assembly/Assembly.step) · [Все детали STEP](models/All_parts.step) · [Корпус и крышка STEP](models/housing/Housing_and_cover.step)

## Как открыть и изменить

Для просмотра откройте STEP, для редактирования — соответствующий FCStd из таблицы моделей. Редактируйте штатные объекты и эскизы FreeCAD. Макросы и дополнительные Python-модули не нужны. Документы независимы: при изменении сопрягаемых размеров согласуйте их между деталями. Для печати используйте STL; после редактирования экспортируйте изменённую деталь заново.

## Необходимый крепёж

| Крепёж | Количество |
|---|---:|
| Термовставка Ruthex RX-M3×5,7 | 2 |
| Потайной винт M3×8 | 2 |
| Винт M3×16 с полукруглой головкой | 4 |
| Винт M2×4 для PCB (предварительно) | 4 |
| Настенный шуруп Ø5 мм | 2 |
| Подходящий к стене дюбель или анкер | 2 |

Термовставки устанавливаются заподлицо в глухие отверстия Ø4 мм глубиной 7 мм, в торце толщиной 10 мм. Корпус крепится изнутри винтами M3×8 до установки платы. Винты M3×16 крепят крышку к стойкам корпуса (подготовить резьбу M3). Посадку платы, длины крепежа и прочность напечатанного соединения необходимо проверить на реальных деталях.
