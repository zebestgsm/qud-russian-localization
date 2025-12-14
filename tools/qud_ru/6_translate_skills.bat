@echo off
cd /d "%~dp0"
echo ================================================
echo ПЕРЕВОД SKILLS.XML (Навыки)
echo ================================================
echo.
python translate_generic_v2.py Skills.xml skills
pause

