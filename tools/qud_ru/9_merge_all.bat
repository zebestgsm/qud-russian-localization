@echo off
cd /d "%~dp0"
echo ================================================
echo ОБЪЕДИНЕНИЕ ВСЕХ ПЕРЕВОДОВ
echo ================================================
echo.
python merge_translations.py
pause

