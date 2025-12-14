@echo off
cd /d "%~dp0"
echo ================================================
echo CAVES OF QUD - Извлечение строк для перевода
echo ================================================
echo.

python extract_all.py

echo.
echo ================================================
if errorlevel 1 (
    echo ОШИБКА! См. вывод выше.
    pause
    exit /b 1
)

echo ГОТОВО!
echo.
echo Результат: extracted\all_strings.json
echo.
pause

