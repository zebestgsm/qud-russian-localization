@echo off
cd /d "%~dp0"
echo ================================================
echo ПЕРЕВОД CONVERSATIONS.XML (Диалоги)
echo ================================================
echo.
python translate_generic_v2.py Conversations.xml conversations
pause

