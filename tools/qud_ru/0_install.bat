@echo off
cd /d "%~dp0"
echo ================================================
echo УСТАНОВКА БИБЛИОТЕК ДЛЯ ПЕРЕВОДА
echo ================================================
echo.
echo Устанавливаю googletrans (Google Translate API)...
echo.

pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ================================================
    echo ОШИБКА установки!
    echo.
    echo Убедитесь, что Python установлен и добавлен в PATH.
    echo ================================================
    pause
    exit /b 1
)

echo.
echo ================================================
echo ✓ Библиотеки установлены!
echo.
echo Теперь запустите: 2_translate_books.bat
echo ================================================
pause

