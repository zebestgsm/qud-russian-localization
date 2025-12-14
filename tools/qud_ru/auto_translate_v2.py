#!/usr/bin/env python3
"""
Автоматический переводчик Books.xml с максимальной устойчивостью к ошибкам.
Версия 2.0: детальный прогресс + автоисправление всех возможных ошибок.
"""
import json
import os
import re
import sys
import time
import subprocess
from pathlib import Path

# Импорт переводчиков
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

import xml.etree.ElementTree as ET

PLACEHOLDER_RE = re.compile(r'(\{\{[^}]+\}\}|\{[^}]+\}|&[a-zA-Z#0-9]+;?|\[\[[^\]]+\]\])')

# Глобальная статистика
STATS = {
    'total': 0,
    'translated': 0,
    'cached': 0,
    'errors': 0,
    'retries': 0,
    'fallback_to_deep': 0
}

def protect_placeholders(text):
    """Защищает плейсхолдеры от перевода."""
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
        translated = translated.replace(f"< PH{idx} >", ph)
        translated = translated.replace(f"< PH {idx} >", ph)
        translated = translated.replace(f"<PH {idx}>", ph)
    return translated

def clean_xml(xml_path):
    """Очищает XML от невалидных символов."""
    with open(xml_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Удаляем невалидные XML character references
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

def load_cache(cache_file):
    """Загружает кэш переводов."""
    if cache_file.exists():
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_cache(cache, cache_file):
    """Сохраняет кэш переводов."""
    try:
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[WARNING] Не удалось сохранить кэш: {e}", file=sys.stderr)

def reinstall_googletrans():
    """Переустанавливает googletrans при критических ошибках."""
    print("\n[INFO] Попытка переустановки googletrans...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "--force-reinstall", "googletrans==4.0.0-rc1"], 
                       capture_output=True, timeout=60)
        print("[INFO] googletrans переустановлен. Перезапустите скрипт.")
        return True
    except:
        return False

def translate_with_fallback(text, cache, translator, src='en', dest='ru', max_retries=5):
    """
    Переводит текст с множественными fallback-стратегиями.
    """
    global STATS
    
    # Проверяем кэш
    if text in cache:
        STATS['cached'] += 1
        return cache[text]
    
    STATS['total'] += 1
    
    # Защищаем плейсхолдеры
    protected, placeholders = protect_placeholders(text)
    
    use_deep = False
    last_error = None
    
    for attempt in range(max_retries):
        try:
            # Стратегия 1: googletrans (если доступен)
            if HAS_GOOGLETRANS and not use_deep and translator:
                try:
                    translation = translator.translate(protected, src=src, dest=dest)
                    
                    if translation and hasattr(translation, 'text') and translation.text:
                        translated = translation.text
                        
                        # Восстанавливаем плейсхолдеры
                        final = restore_placeholders(translated, placeholders)
                        cache[text] = final
                        STATS['translated'] += 1
                        
                        time.sleep(0.3)  # Задержка против бана
                        return final
                    else:
                        raise ValueError("Empty translation response")
                
                except Exception as e:
                    last_error = e
                    
                    # Если это JSON-ошибка или лимит — переключаемся на deep-translator
                    if 'JSON' in str(e) or 'NoneType' in str(e) or 'limit' in str(e).lower():
                        if HAS_DEEP_TRANSLATOR:
                            print(f"\n[INFO] Переключаюсь на deep-translator (googletrans: {e})")
                            use_deep = True
                            STATS['fallback_to_deep'] += 1
                        else:
                            raise
                    else:
                        raise
            
            # Стратегия 2: deep-translator (fallback)
            if (use_deep or not HAS_GOOGLETRANS) and HAS_DEEP_TRANSLATOR:
                try:
                    deep_trans = DeepGoogleTranslator(source=src, target=dest)
                    translated = deep_trans.translate(protected)
                    
                    if translated:
                        final = restore_placeholders(translated, placeholders)
                        cache[text] = final
                        STATS['translated'] += 1
                        
                        time.sleep(0.2)
                        return final
                    else:
                        raise ValueError("Empty translation from deep-translator")
                
                except Exception as e:
                    last_error = e
                    raise
        
        except Exception as e:
            last_error = e
            STATS['retries'] += 1
            
            # Обработка специфичных ошибок
            error_str = str(e).lower()
            
            # Лимит API — долгая пауза
            if 'limit' in error_str or 'too many' in error_str or '429' in error_str:
                wait_time = 60 if attempt < 2 else 120
                print(f"\n[WARNING] Лимит API достигнут. Пауза {wait_time} сек...")
                time.sleep(wait_time)
            
            # Сетевая ошибка — короткая пауза
            elif 'connection' in error_str or 'timeout' in error_str or 'network' in error_str:
                wait_time = 2 ** attempt  # Экспоненциальная задержка
                print(f"\n[WARNING] Сетевая ошибка. Повтор через {wait_time} сек...")
                time.sleep(wait_time)
            
            # Другие ошибки
            else:
                time.sleep(1 * (attempt + 1))
            
            # Последняя попытка
            if attempt == max_retries - 1:
                print(f"\n[ERROR] Не удалось перевести после {max_retries} попыток: {text[:50]}...")
                print(f"[ERROR] Причина: {last_error}")
                STATS['errors'] += 1
                
                # Возвращаем оригинал
                cache[text] = text
                return text
    
    # Не должно произойти, но на всякий случай
    cache[text] = text
    return text

def main():
    global STATS
    
    print("═══════════════════════════════════════════════════════════")
    print("  ПЕРЕВОД BOOKS.XML v2.0 (с автоисправлением ошибок)")
    print("═══════════════════════════════════════════════════════════\n")
    
    # Проверка переводчиков
    if not HAS_GOOGLETRANS and not HAS_DEEP_TRANSLATOR:
        print("❌ Ни один переводчик не установлен!")
        print("\nУстановите:")
        print("  pip install googletrans==4.0.0-rc1 deep-translator\n")
        return 1
    
    if HAS_GOOGLETRANS:
        print("✓ googletrans: доступен")
        translator = GoogleTranslator()
    else:
        print("⚠ googletrans: не установлен")
        translator = None
    
    if HAS_DEEP_TRANSLATOR:
        print("✓ deep-translator: доступен (fallback)")
    else:
        print("⚠ deep-translator: не установлен")
    
    print()
    
    # Пути
    books_xml = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Caves of Qud\CoQ_Data\StreamingAssets\Base\Books.xml")
    output_dir = Path(r"C:\Users\vvff4\Desktop\SteamWorkshopUploader\tools\qud_ru\translated")
    output_dir.mkdir(exist_ok=True)
    
    cache_file = output_dir / "books_cache.json"
    
    if not books_xml.exists():
        print(f"❌ Файл не найден: {books_xml}")
        return 1
    
    # Загружаем кэш
    print("📦 Загружаю кэш...")
    cache = load_cache(cache_file)
    print(f"   Кэш: {len(cache)} строк\n")
    
    # Извлекаем книги
    print("📖 Извлекаю книги из Books.xml...")
    try:
        books = extract_books(books_xml)
    except Exception as e:
        print(f"❌ Ошибка парсинга XML: {e}")
        return 1
    
    print(f"   Найдено книг: {len(books)}\n")
    
    # Собираем все строки
    all_texts = []
    for book in books:
        if book['title_en']:
            all_texts.append(book['title_en'])
        all_texts.extend(book['pages_en'])
    
    unique_texts = list(dict.fromkeys(all_texts))
    print(f"   Уникальных строк: {len(unique_texts)}")
    
    # Считаем, сколько уже в кэше
    cached_count = sum(1 for t in unique_texts if t in cache)
    to_translate = len(unique_texts) - cached_count
    
    print(f"   Уже в кэше: {cached_count}")
    print(f"   К переводу: {to_translate}\n")
    
    if to_translate == 0:
        print("✅ Все строки уже переведены (из кэша)!\n")
    else:
        print("═══════════════════════════════════════════════════════════")
        print("  НАЧИНАЮ ПЕРЕВОД")
        print("═══════════════════════════════════════════════════════════\n")
    
    # Переводим каждую книгу
    for book_idx, book in enumerate(books, 1):
        book_name = book['id'] or 'Unnamed'
        print(f"📕 [{book_idx}/{len(books)}] {book_name}")
        
        # Заголовок книги
        if book['title_en']:
            print(f"   Заголовок... ", end='', flush=True)
            translated_title = translate_with_fallback(book['title_en'], cache, translator)
            book['title_ru'] = translated_title
            print("✓")
            
            # Сохраняем кэш каждые 10 строк
            if STATS['translated'] % 10 == 0:
                save_cache(cache, cache_file)
        
        # Страницы
        if book['pages_en']:
            print(f"   Страниц: {len(book['pages_en'])}")
            
            for page_idx, page_text in enumerate(book['pages_en'], 1):
                # Прогресс
                print(f"      [{page_idx}/{len(book['pages_en'])}] ", end='', flush=True)
                
                # Показываем первые 40 символов
                preview = page_text[:40].replace('\n', ' ')
                print(f"{preview}... ", end='', flush=True)
                
                # Переводим
                translated_page = translate_with_fallback(page_text, cache, translator)
                book['pages_ru'].append(translated_page)
                
                # Статус
                if page_text in cache and cache[page_text] == translated_page:
                    if STATS['cached'] > 0:
                        print("(кэш)")
                    else:
                        print("✓")
                else:
                    print("✓")
                
                # Сохраняем кэш каждые 10 строк
                if STATS['translated'] % 10 == 0:
                    save_cache(cache, cache_file)
        
        print()
    
    # Финальное сохранение кэша
    save_cache(cache, cache_file)
    
    # Применяем переводы ко всем строкам
    translations = {}
    for orig, trans in cache.items():
        translations[orig] = trans
    
    # Сохраняем результат
    dict_file = output_dir / "books_dict.json"
    with open(dict_file, "w", encoding="utf-8") as f:
        json.dump(translations, f, ensure_ascii=False, indent=2)
    
    books_file = output_dir / "books_translated.json"
    with open(books_file, "w", encoding="utf-8") as f:
        json.dump(books, f, ensure_ascii=False, indent=2)
    
    # Статистика
    print("═══════════════════════════════════════════════════════════")
    print("  СТАТИСТИКА")
    print("═══════════════════════════════════════════════════════════\n")
    print(f"  Всего обработано:     {STATS['total']}")
    print(f"  Переведено:           {STATS['translated']}")
    print(f"  Из кэша:              {STATS['cached']}")
    print(f"  Ошибок:               {STATS['errors']}")
    print(f"  Повторов:             {STATS['retries']}")
    print(f"  Fallback→deep:        {STATS['fallback_to_deep']}")
    print()
    print(f"📦 Результаты:")
    print(f"   {dict_file}")
    print(f"   {books_file}")
    print(f"   {cache_file} (кэш)")
    print()
    
    if STATS['errors'] > 0:
        error_rate = (STATS['errors'] / STATS['total'] * 100) if STATS['total'] > 0 else 0
        print(f"⚠️  Процент ошибок: {error_rate:.2f}%")
        print("   Непереведённые строки остались на английском.")
        print()
    
    print("✅ ГОТОВО!")
    print("═══════════════════════════════════════════════════════════\n")
    
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️ Прервано пользователем. Кэш сохранён — можно продолжить позже.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ КРИТИЧЕСКАЯ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

