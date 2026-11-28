# Источники размеров и идентификация

Публичные описания близкого OEM-изделия (не подтверждают ревизию PCB):

- Milochic, 4 клавиши, акрил, USB-C, Outemu Red, 100×35×30 мм: https://market.yandex.ru/card/milochic-klaviatura-provodnaya-programmiruyemaya-mekhanicheskaya-igrovaya-klaviatura-rgb-macro-4-key-dlya-odnoy-ruki-chernaya-angliyskaya-raskladka-chernyy/5915747800
- OnBuy, аналогичная спецификация: https://www.onbuy.com/gb/p/rgb-4-custom-keypad-macro-knob-gaming-programmable-mechanical-hot-swap-keyboard-for-photoshop-drawi~p105934520/
- ATUOTIN, общее руководство 3/4 клавиши: https://manuals.plus/ae/3256811965325438
- Открытый самостоятельный проект 4xMacropad, для сравнения, не донор размеров: https://github.com/tobychui/4xMacropad

Габариты 100×35×30 относятся к исходному изделию целиком, не к PCB. Прямой заводской чертёж и достоверные размеры посадки не найдены. 96×30×1,6 — гипотеза для компоновки. Шаг 21,1 мм, положение USB и условные точки крепления перенесены из предыдущего анализа STL пользователя (`references/source_analysis_R3.txt`); реальные отверстия и PCB не измерены. Оригинальные фотографии и STL в публичный комплект не включены. Локальные копии можно хранить в `references/private/`, исключённой из Git.

## Второй проект, учтённый в R7, сохранён в R8

Из предоставленного архива `MacroKeyboardWallMount(1).zip` изучены README, `scripts/model.py`, `scripts/freecad_backend.py`, `scripts/generate_model.FCMacro`, `docs/parameters.md` и `docs/validation.md`. Он использует нативное CSG-дерево и формулы Spreadsheet, 19,05 мм шага, 90×28 мм PCB, угол 30°, вынос 55 мм до начала локальной системы и межосевое расстояние винтов 50 мм. Эти размеры не являются данными измерения и не заменяют восстановленные значения R5. В R7 перенесён принцип связанных параметров, независимого экспорта и проверки хода в девяти положениях; код из архива не включён, поскольку лицензия не указана.

R7: из `scripts/model.py` перенесены численные параметры KeyBaseWidth/Length=18, KeyTopWidth=13, KeyTopLength=14, KeyHeight=11, KeyRestZ=13, LipHeightAboveBase=4.5, RetainingLip=1.5, KeyClearance=0.5, CoverHoleRadius=0.6, KeyTravel=4 и принцип линейного сужения. В оригинале прямо сказано, что стенки кейкапа и крестовина опущены; внутренняя полость, заготовка посадки и стрелки — новые проектные решения. Шаг 21.1 оставлен из старых STL.

## Оформление чертежей

- [FreeCad-GOST-Templates / RU_GOST_ESKD](https://github.com/xSpVx/FreeCad-GOST-Templates/tree/master/RU_GOST_ESKD) — исходные форматки TechDraw, автор -=SpV=-. Присланные SVG А4 просмотрены; для опционального локального листа используется оригинальный файл, не его имитация. Основной комплект — независимые справочные листы А3 без штампа.
- [GOSTRUS type A](https://fontlibrary.org/en/font/gostrus-type-a) — чертёжный шрифт, использованный в PDF. Файлы шрифтов не распространяются с проектом.

## R9: источники для посадки MX

- [Outemu RGB Red PG150R11](https://telcontar.net/KBK/SwitchCollection/switch?id=94): линейный переключатель с прозрачным верхом, монтаж в пластине, посадка Cherry MX. Это вероятное семейство, а не однозначная идентификация экземпляра.
- [Cherry MX Series, чертёж, стр. 2](https://www.farnell.com/datasheets/1792245.pdf): ширина 15,6 мм, высота корпуса 11,6 мм, выступ штока 3,6 мм, габаритная высота над PCB 15,2 мм, номинальный ход 4 мм.
- [Deskthority, Keycap mount](https://deskthority.net/wiki/Keycap_mount): номинал гнезда 4,1 +0,05 мм, ширина пазов 1,17 ±0,02 мм по чертежу Cherry. Для печати выбраны пробные варианты, а не заводской допуск.
- [Outemu Red, RTINGS](https://www.rtings.com/keyboard-switch/reviews/outemu/red): независимый тест подтверждает 3-pin и MX-style, измеренный ход 3,9 мм.
- [Outemu Red, Thekapco](https://www.thekapco.com/products/outemu-red-switch): номинальный ход 4 мм и MX stem.

Размеры просвета направляющей, точный профиль мужского креста, геометрия платы, компоненты и клипсы не получены из заводского чертежа. Скругления и вогнутость кейкапа — новое проектное решение по визуальному референсу, не обмер оригинала.
