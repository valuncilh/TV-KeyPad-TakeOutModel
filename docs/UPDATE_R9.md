# Обновление R8 → R9

Проверьте `git status`: завершите начатый rebase/merge и сохраните пользовательские изменения до обновления. Закройте FreeCAD. Скопируйте старый FCStd вне репозитория; новый модуль требует новый FCStd. Старый README сохраните отдельно, чтобы перенести собственное описание и фотографии. Распакованная R9 не удаляет ваши `docs/photos/`. Откройте STEP для просмотра, затем создайте новый FCStd из `cad/TV_Keypad.FCMacro`.

`git add -A`, `git diff --cached --stat`, `git commit -m "Add MX keycaps and fit tests"`, `git push origin main`. Если Git отклонит push, не используйте force; синхронизируйте ветку и разрешите конфликт.
