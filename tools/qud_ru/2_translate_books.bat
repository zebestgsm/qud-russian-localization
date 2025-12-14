@echo off
cd /d "%~dp0"
echo ================================================
echo ПЕРЕВОД BOOKS.XML (Книги в игре)
echo ================================================
echo.
echo Это займёт 5-15 минут (зависит от скорости интернета).
echo Переводятся все книги с сохранением плейсхолдеров.
echo.
pause

python auto_translate_v2.py

if errorlevel 1 (
    echo.
    echo ================================================
    echo ОШИБКА! См. вывод выше.
    echo.
    echo Если не установлены библиотеки - запустите 0_install.bat
    echo ================================================
    pause
    exit /b 1
)

echo.
echo ================================================
echo ✓ ГОТОВО!
echo.
echo Результат: translated\books_dict.json
echo           translated\books_translated.json
echo.
echo Следующий шаг: запустите 3_translate_conversations.bat
echo ================================================
pause

