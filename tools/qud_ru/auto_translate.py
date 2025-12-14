#!/usr/bin/env python3
"""
Автоматический переводчик строк Caves of Qud с сохранением плейсхолдеров.
Использует googletrans (бесплатный) для массового перевода.
"""
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

# Попытка импорта переводчиков
try:
    from googletrans import Translator as GoogleTranslator
    HAS_GOOGLETRANS = True
except ImportError:
    HAS_GOOGLETRANS = False

try:
    from deep_translator import GoogleTranslator as DeepGoogleTranslator
    HAS_DEEP_TRANSLATOR = True
except ImportError:
    HAS_DEEP_TRANSLATOR = False

if not HAS_GOOGLETRANS and not HAS_DEEP_TRANSLATOR:
    print("[WARNING] Ни один переводчик не установлен!")
    print("Установите: pip install googletrans==4.0.0-rc1 deep-translator")

PLACEHOLDER_RE = re.compile(r'(\{\{[^}]+\}\}|\{[^}]+\}|&[a-zA-Z#0-9]+;?|\[\[[^\]]+\]\])')

def protect_placeholders(text):
    """Заменяет плейсхолдеры на защищённые маркеры перед переводом."""
    placeholders = []
    def replacer(match):
        idx = len(placeholders)
        placeholders.append(match.group(0))
        return f"<PH{idx}>"
    
    protected = PLACEHOLDER_RE.sub(replacer, text)
    return protected, placeholders

def restore_placeholders(translated, placeholders):
    """Восстанавливает плейсхолдеры после перевода."""
    for idx, ph in enumerate(placeholders):
        translated = translated.replace(f"<PH{idx}>", ph)
        # На случай, если переводчик добавил пробелы
        translated = translated.replace(f"< PH{idx} >", ph)
        translated = translated.replace(f"< PH {idx} >", ph)
    return translated

def translate_batch(texts, translator, src='en', dest='ru', delay=0.5, max_retries=3):
    """Переводит порцию текстов с защитой плейсхолдеров."""
    results = []
    use_deep = False  # Флаг переключения на deep-translator
    
    for text in texts:
        translated_ok = False
        
        for attempt in range(max_retries):
            try:
                # Защищаем плейсхолдеры
                protected, placeholders = protect_placeholders(text)
                
                # Переводим
                if HAS_GOOGLETRANS and not use_deep:
                    try:
                        translation = translator.translate(protected, src=src, dest=dest)
                        
                        # Проверяем, что перевод валидный
                        if translation and hasattr(translation, 'text') and translation.text:
                            translated = translation.text
                        else:
                            raise ValueError("Empty translation response")
                    except Exception as google_err:
                        # Переключаемся на deep-translator
                        if HAS_DEEP_TRANSLATOR and attempt == 0:
                            print("[INFO] Переключаюсь на deep-translator (googletrans нестабилен)", file=sys.stderr)
                            use_deep = True
                            raise  # Retry с deep-translator
                        else:
                            raise
                
                if use_deep and HAS_DEEP_TRANSLATOR:
                    deep_trans = DeepGoogleTranslator(source=src, target=dest)
                    translated = deep_trans.translate(protected)
                    
                    if not translated:
                        raise ValueError("Empty translation from deep-translator")
                
                if not HAS_GOOGLETRANS and not HAS_DEEP_TRANSLATOR:
                    # Нет переводчиков — возвращаем оригинал
                    translated = protected
                
                # Восстанавливаем плейсхолдеры
                final = restore_placeholders(translated, placeholders)
                results.append(final)
                translated_ok = True
                
                # Задержка, чтобы не забанили
                time.sleep(delay if not use_deep else delay / 2)
                break  # Успех — выходим из retry-цикла
                
            except Exception as e:
                if attempt < max_retries - 1:
                    # Ещё есть попытки — увеличиваем задержку
                    time.sleep(delay * (attempt + 2))
                else:
                    # Все попытки исчерпаны
                    print(f"[ERROR] Не удалось перевести после {max_retries} попыток: {text[:50]}... | {e}", file=sys.stderr)
                    results.append(text)  # Возвращаем оригинал
        
        if not translated_ok and len(results) < len([t for t in texts if texts.index(t) <= texts.index(text)]):
            results.append(text)
    
    return results

def clean_xml(xml_path):
    """Очищает XML от невалидных символов (&#x0; - &#x1F; кроме TAB/LF/CR)."""
    with open(xml_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Удаляем невалидные XML character references
    import re
    # Паттерн для &#xN; где N в диапазоне 0x0-0x1F (кроме 0x9, 0xA, 0xD)
    invalid_chars = r'&#x[0-8BbCcEeFf];|&#x1[0-9A-Fa-f];|&#[0-8];|&#1[0-9];|&#2[0-9];|&#3[01];'
    content = re.sub(invalid_chars, '', content)
    
    return content

def extract_books(xml_path):
    """Извлекает все книги из Books.xml."""
    cleaned_xml = clean_xml(xml_path)
    root = ET.fromstring(cleaned_xml)
    
    books = []
    for book in root.findall('.//book'):
        book_data = {
            'id': book.get('ID', ''),
            'title_en': book.get('Title', ''),
            'title_ru': '',
            'pages_en': [],
            'pages_ru': []
        }
        
        for page in book.findall('.//page'):
            if page.text and page.text.strip():
                book_data['pages_en'].append(page.text.strip())
        
        books.append(book_data)
    
    return books

def main():
    if not HAS_GOOGLETRANS and not HAS_DEEP_TRANSLATOR:
        print("\n❌ Для работы нужен переводчик!")
        print("Установите командой:\n  pip install googletrans==4.0.0-rc1 deep-translator\n")
        return 1
    
    if HAS_GOOGLETRANS:
        print("🌐 Инициализация переводчика (googletrans)...")
        translator = GoogleTranslator()
    elif HAS_DEEP_TRANSLATOR:
        print("🌐 Инициализация переводчика (deep-translator)...")
        translator = None  # deep-translator создаётся на лету в translate_batch
    else:
        translator = None
    
    # Путь к Books.xml
    books_xml = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Caves of Qud\CoQ_Data\StreamingAssets\Base\Books.xml")
    
    if not books_xml.exists():
        print(f"❌ Файл не найден: {books_xml}")
        return 1
    
    print("📖 Извлекаю книги из Books.xml...")
    books = extract_books(books_xml)
    print(f"   Найдено книг: {len(books)}")
    
    # Собираем все уникальные строки для перевода
    all_texts = []
    for book in books:
        if book['title_en']:
            all_texts.append(book['title_en'])
        all_texts.extend(book['pages_en'])
    
    # Дедупликация
    unique_texts = list(dict.fromkeys(all_texts))
    print(f"   Уникальных строк для перевода: {len(unique_texts)}")
    
    # Переводим порциями
    print("\n🔄 Начинаю перевод (это займёт 5-15 минут)...")
    
    batch_size = 50
    translations = {}
    
    for i in range(0, len(unique_texts), batch_size):
        batch = unique_texts[i:i+batch_size]
        progress = f"{i+len(batch)}/{len(unique_texts)}"
        print(f"   Перевод {progress}...", end="\r")
        
        translated_batch = translate_batch(batch, translator, delay=0.3)
        
        for orig, trans in zip(batch, translated_batch):
            translations[orig] = trans
    
    print(f"\n✅ Переведено: {len(translations)} строк")
    
    # Применяем переводы к книгам
    for book in books:
        if book['title_en'] in translations:
            book['title_ru'] = translations[book['title_en']]
        
        for page_en in book['pages_en']:
            if page_en in translations:
                book['pages_ru'].append(translations[page_en])
            else:
                book['pages_ru'].append(page_en)
    
    # Сохраняем результат
    output_dir = Path(r"C:\Users\vvff4\Desktop\SteamWorkshopUploader\tools\qud_ru\translated")
    output_dir.mkdir(exist_ok=True)
    
    # Словарь для мода
    dict_file = output_dir / "books_dict.json"
    with open(dict_file, "w", encoding="utf-8") as f:
        json.dump(translations, f, ensure_ascii=False, indent=2)
    
    # Структурированные книги
    books_file = output_dir / "books_translated.json"
    with open(books_file, "w", encoding="utf-8") as f:
        json.dump(books, f, ensure_ascii=False, indent=2)
    
    print(f"\n📦 Результаты сохранены:")
    print(f"   {dict_file}")
    print(f"   {books_file}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

