# Публикация на GitHub (CachyOS)

Репозиторий: https://github.com/valuncilh/TV-KeyPad-TakeOutModel

1. Распакуйте финальный ZIP в **новую** папку, чтобы не смешать старые версии.

```bash
mkdir -p ~/projects/TV-KeyPad-TakeOutModel-final
cd ~/projects/TV-KeyPad-TakeOutModel-final
unzip -o ~/Загрузки/TV-KeyPad-TakeOutModel_Final.zip
```

2. Просмотрите сборку и PDF (в отдельных терминалах или после закрытия программы).

```bash
freecad models/STEP/00_Assembly.step
xdg-open drawings/TVK_Drawings.pdf
```

3. Создайте FCStd по [EDIT.md](EDIT.md). При установке модуля подтвердите замену старых файлов. Сохраните `cad/TV_Keypad.FCStd`. Закройте и вновь откройте FreeCAD; проверьте F5 и возврат параметра `extra` к 15. Если при создании TechDraw возникнет ошибка, не публикуйте FCStd как проверенный: приложите текст Report view. PDF/STEP/STL уже входят в архив.

4. Выполните команды из корня проекта. Не добавляйте чужие фотографии, шрифты или сторонние шаблоны без разрешения.

```bash
git init -b main
git add .
git status --short
git diff --cached --stat
git commit -m "Initial R8 CAD prototype with drawings"
git remote add origin git@github.com:valuncilh/TV-KeyPad-TakeOutModel.git
git ls-remote --heads origin
```

Если последняя команда прошла успешно и не вывела веток (пустой репозиторий):

```bash
git push -u origin main
```

Если ветка `main` уже есть, не используйте `--force`: склонируйте репозиторий в отдельную папку и перенесите в него файлы проекта, проверьте diff, затем сделайте commit и push.

5. Откройте страницу репозитория, проверьте рендер README и ссылки. Для релиза можно создать тег `v0.1.0`, отметить Pre-release, прикрепить `models/print-stl.zip` и PDF. Лицензию на собственные исходники выберите самостоятельно.
