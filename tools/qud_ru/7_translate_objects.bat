@echo off
cd /d "%~dp0"
echo ================================================
echo ПЕРЕВОД OBJECTBLUEPRINTS (Предметы/существа)
echo ================================================
echo.
echo ⚠️ ВНИМАНИЕ: Это самый большой раздел!
echo    Перевод займёт 30-60 минут.
echo    Обрабатывается 14 файлов из папки ObjectBlueprints/
echo.
pause
python translate_objects_all.py
pause

