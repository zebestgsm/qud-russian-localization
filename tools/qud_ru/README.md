# Caves of Qud — Инструменты русификации

Полный набор скриптов для создания максимально качественного русификатора Caves of Qud.

## 🚀 Быстрый старт

**Запустите:** `MASTER_TRANSLATE_ALL.bat`

Этот скрипт автоматически:
- Установит библиотеки (googletrans)
- Переведёт все XML-файлы игры (Books, Conversations, Quests, Mutations, Skills, Objects)
- Валидирует переводы (проверит плейсхолдеры `{{...}}`, `&y`, `{var}`)
- Создаст глоссарий терминов
- Объединит всё в финальный `ru.json` для мода
- Проверит качество

⏱️ **Время:** 1-2 часа (зависит от скорости интернета)

---

## 📁 Структура инструментов

### Основные скрипты

| Файл | Описание |
|------|----------|
| `MASTER_TRANSLATE_ALL.bat` | **Главный скрипт** — запускает весь процесс автоматически |
| `0_install.bat` | Установка библиотек (googletrans) |
| `2_translate_books.bat` | Перевод Books.xml (книги) |
| `3_translate_conversations.bat` | Перевод Conversations.xml (диалоги) |
| `4_translate_quests.bat` | Перевод Quests.xml (квесты) |
| `5_translate_mutations.bat` | Перевод Mutations.xml (мутации) |
| `6_translate_skills.bat` | Перевод Skills.xml (навыки) |
| `7_translate_objects.bat` | Перевод ObjectBlueprints.xml (предметы/существа) |
| `9_merge_all.bat` | Объединение всех переводов в `ru.json` |

### Python-модули

| Файл | Назначение |
|------|------------|
| `auto_translate.py` | Перевод Books.xml с защитой плейсхолдеров |
| `translate_generic.py` | Универсальный переводчик для любых XML |
| `validate_all.py` | Валидация: проверка плейсхолдеров, &-кодов |
| `create_glossary.py` | Создание глоссария терминов Qud |
| `merge_translations.py` | Объединение всех словарей в финальный ru.json |
| `quality_check.py` | Финальная проверка качества |

---

## 🛠️ Ручной режим (пошагово)

Если хотите контролировать каждый этап:

```batch
1. 0_install.bat              # Установка библиотек
2. 2_translate_books.bat       # Books (~5-15 мин)
3. 3_translate_conversations.bat # Conversations (~10-20 мин)
4. 4_translate_quests.bat      # Quests (~5-10 мин)
5. 5_translate_mutations.bat   # Mutations (~3-5 мин)
6. 6_translate_skills.bat      # Skills (~3-5 мин)
7. 7_translate_objects.bat     # Objects (~30-60 мин)
8. python validate_all.py      # Валидация
9. python create_glossary.py   # Глоссарий
10. 9_merge_all.bat            # Объединение
11. python quality_check.py    # Проверка качества
```

---

## 📊 Результаты

После завершения:

```
tools/qud_ru/
├── translated/           # Промежуточные словари (books_dict.json, quests_dict.json и т.д.)
├── glossary/             # Глоссарий терминов Qud (qud_terms.json, qud_terms.txt)
├── validated/            # Отчёты валидации (validation_report.txt)
├── quality/              # Отчёты проверки качества (quality_report.txt)
└── ../../WorkshopContent/qud-ru-creative/i18n/ru.json  # ФИНАЛЬНЫЙ файл для мода
```

---

## 🎮 Тестирование в игре

1. Запустите Caves of Qud
2. Переводы применятся автоматически (через `TranslateHook.cs`)
3. Проверьте:
   - Главное меню
   - Диалоги с NPC
   - Описания предметов/мутаций
   - Книги

---

## ⚙️ Как это работает

### 1. Защита плейсхолдеров

Перед переводом:
```
"{{W|Song}} of the {{c|Sky-Bear}}"
     ↓
"<PH0> of the <PH1>"  → перевод → "<PH0> небесного <PH1>"
     ↓
"{{W|Song}} небесного {{c|Sky-Bear}}"
```

### 2. Валидация

Проверяет, что после перевода:
- Все `{{...}}` плейсхолдеры на месте
- Все `&y` цветовые коды сохранены
- Все `[[...]]` интерактивные элементы целы

### 3. Глоссарий

Извлекает:
- Имена собственные (Eaters, Resheph, Qud)
- Названия локаций (Joppa, Grit Gate)
- Термины (True Kin, Mutant, Baetyl)

Для обеспечения консистентности перевода.

---

## 📦 Требования

- **Python 3.8+**
- **googletrans==4.0.0-rc1** (установится автоматически через `0_install.bat`)
- **Интернет** (Google Translate работает онлайн)

---

## 🚀 Публикация в Steam Workshop

После завершения перевода:

1. Откройте `C:\Users\vvff4\Desktop\SteamWorkshopUploader\`
2. Запустите `SteamWorkshopUploader.exe`
3. Выберите папку: `WorkshopContent\qud-ru-creative\`
4. Нажмите "Upload"

---

## 📝 Ручная корректировка

Если нужно исправить переводы:

1. Откройте `WorkshopContent\qud-ru-creative\i18n\ru.json`
2. Найдите строку (Ctrl+F)
3. Отредактируйте перевод
4. Сохраните
5. Запустите игру — изменения применятся сразу

---

## ❓ FAQ

**Q: Перевод занимает слишком много времени**  
A: Это нормально для ObjectBlueprints.xml (30-60 минут). Google Translate имеет лимиты скорости.

**Q: Ошибка "googletrans not found"**  
A: Запустите `0_install.bat` или вручную: `pip install googletrans==4.0.0-rc1`

**Q: Плейсхолдеры сломались**  
A: Запустите `python validate_all.py` — он покажет, где именно. Исправьте в `ru.json`.

**Q: Как улучшить качество?**  
A: Откройте `glossary\qud_terms.txt` — там список терминов для ручной проверки.

---

## 📄 Лицензия

Инструменты: MIT License  
Caves of Qud: © Freehold Games
