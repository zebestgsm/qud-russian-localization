@echo off
cd /d "%~dp0"
echo ================================================
echo ПЕРЕВОД QUESTS.XML (Квесты)
echo ================================================
echo.
python translate_generic_v2.py Quests.xml quests
pause

