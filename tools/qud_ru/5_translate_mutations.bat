@echo off
cd /d "%~dp0"
echo ================================================
echo ПЕРЕВОД MUTATIONS.XML (Мутации)
echo ================================================
echo.
python translate_generic_v2.py Mutations.xml mutations
pause

