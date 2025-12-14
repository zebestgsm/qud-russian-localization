#!/usr/bin/env python3
"""
Переводит ВСЕ файлы из папки ObjectBlueprints/ (Creatures, Items, Foods и т.д.)
"""
import json
import re
import sys
import time
from pathlib import Path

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

TRANSLATABLE_ATTRS = {
    "DisplayText", "Title", "Name", "Description", "Short", "Long",
    "Text", "Label", "Value", "TinkerDisplayName", "DisplayName"
}

PLACEHOLDER_RE = re.compile(r'(\{\{[^}]+\}\}|\{[^}]+\}|&[a-zA-Z#0-9]+;?|\[\[[^\]]+\]\])')

STATS = {
    'total': 0,
    'translated': 0,
    'cached': 0,
    'errors': 0,
    'fallback_to_deep': 0
}

def protect_placeholders(text):
    placeholders = []
    def replacer(match):
        idx = len(placeholders)
        placeholders.append(match.group(0))
        return f"<PH{idx}>"
    protected = PLACEHOLDER_RE.sub(replacer, text)
    return protected, placeholders

def restore_placeholders(translated, placeholders):
    for idx, ph in enumerate(placeholders):
        translated = translated.replace(f"<PH{idx}>", ph)
        translated = translated.replace(f"< PH{idx} >", ph)
        translated = translated.replace(f"< PH {idx} >", ph)
    return translated

def clean_xml(xml_path):
    with open(xml_path, 'r', encoding='utf-8') as f:
        content = f.read()
    invalid_chars = r'&#x[0-8BbCcEeFf];|&#x1[0-9A-Fa-f];|&#[0-8];|&#1[0-9];|&#2[0-9];|&#3[01];'
    content = re.sub(invalid_chars, '', content)
    return content

def extract_strings(xml_path):
    strings = []
    try:
        cleaned_xml = clean_xml(xml_path)
        root = ET.fromstring(cleaned_xml)
        
        for elem in root.iter():
            for attr, val in elem.attrib.items():
                if attr in TRANSLATABLE_ATTRS and val and len(val.strip()) > 2:
                    if re.search(r'[A-Za-z]', val):
                        strings.append(val.strip())
            
            if elem.text and len(elem.text.strip()) > 2:
                if re.search(r'[A-Za-z]', elem.text):
                    strings.append(elem.text.strip())
    
    except Exception as e:
        print(f"[ERROR] {xml_path.name}: {e}", file=sys.stderr)
    
    return strings

def load_cache(cache_file):
    if cache_file.exists():
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_cache(cache, cache_file):
    try:
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[WARNING] Не удалось сохранить кэш: {e}", file=sys.stderr)

def translate_with_fallback(text, cache, translator, src='en', dest='ru', max_retries=5):
    global STATS
    
    if text in cache:
        STATS['cached'] += 1
        return cache[text]
    
    STATS['total'] += 1
    protected, placeholders = protect_placeholders(text)
    
    use_deep = False
    
    for attempt in range(max_retries):
        try:
            if HAS_GOOGLETRANS and not use_deep and translator:
                try:
                    translation = translator.translate(protected, src=src, dest=dest)
                    
                    if translation and hasattr(translation, 'text') and translation.text:
                        translated = translation.text
                        final = restore_placeholders(translated, placeholders)
                        cache[text] = final
                        STATS['translated'] += 1
                        time.sleep(0.3)
                        return final
                    else:
                        raise ValueError("Empty translation")
                
                except Exception as e:
                    if 'JSON' in str(e) or 'NoneType' in str(e) or 'limit' in str(e).lower():
                        if HAS_DEEP_TRANSLATOR:
                            use_deep = True
                            STATS['fallback_to_deep'] += 1
                        else:
                            raise
                    else:
                        raise
            
            if (use_deep or not HAS_GOOGLETRANS) and HAS_DEEP_TRANSLATOR:
                deep_trans = DeepGoogleTranslator(source=src, target=dest)
                translated = deep_trans.translate(protected)
                
                if translated:
                    final = restore_placeholders(translated, placeholders)
                    cache[text] = final
                    STATS['translated'] += 1
                    time.sleep(0.2)
                    return final
                else:
                    raise ValueError("Empty translation from deep")
        
        except Exception as e:
            error_str = str(e).lower()
            
            if 'limit' in error_str or '429' in error_str:
                wait_time = 60 if attempt < 2 else 120
                print(f"\n[WARNING] Лимит API. Пауза {wait_time} сек...")
                time.sleep(wait_time)
            elif 'connection' in error_str or 'timeout' in error_str:
                wait_time = 2 ** attempt
                time.sleep(wait_time)
            else:
                time.sleep(1 * (attempt + 1))
            
            if attempt == max_retries - 1:
                STATS['errors'] += 1
                cache[text] = text
                return text
    
    cache[text] = text
    return text

def main():
    global STATS
    
    print(f"═══════════════════════════════════════════════════════════")
    print(f"  ПЕРЕВОД OBJECTBLUEPRINTS/ (все файлы)")
    print(f"═══════════════════════════════════════════════════════════\n")
    
    if not HAS_GOOGLETRANS and not HAS_DEEP_TRANSLATOR:
        print("❌ Переводчик не установлен!")
        return 1
    
    if HAS_GOOGLETRANS:
        print("✓ googletrans: доступен")
        translator = GoogleTranslator()
    else:
        print("⚠ googletrans: не установлен")
        translator = None
    
    if HAS_DEEP_TRANSLATOR:
        print("✓ deep-translator: доступен (fallback)\n")
    else:
        print("⚠ deep-translator: не установлен\n")
    
    objects_dir = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Caves of Qud\CoQ_Data\StreamingAssets\Base\ObjectBlueprints")
    
    if not objects_dir.exists():
        print(f"❌ Папка не найдена: {objects_dir}")
        return 1
    
    output_dir = Path(r"C:\Users\vvff4\Desktop\SteamWorkshopUploader\tools\qud_ru\translated")
    output_dir.mkdir(exist_ok=True)
    
    cache_file = output_dir / "objects_cache.json"
    
    print("📦 Загружаю кэш...")
    cache = load_cache(cache_file)
    print(f"   Кэш: {len(cache)} строк\n")
    
    # Список всех XML файлов в папке
    xml_files = list(objects_dir.glob("*.xml"))
    print(f"📖 Найдено файлов: {len(xml_files)}")
    
    # Извлекаем строки из всех файлов
    all_strings = []
    for xml_file in xml_files:
        print(f"   Извлекаю из {xml_file.name}...", end=" ")
        strings = extract_strings(xml_file)
        all_strings.extend(strings)
        print(f"{len(strings)} строк")
    
    # Дедупликация
    unique_strings = list(dict.fromkeys(all_strings))
    print(f"\n   Всего уникальных строк: {len(unique_strings)}\n")
    
    if len(unique_strings) == 0:
        print("⚠️ Нет строк для перевода!")
        return 0
    
    cached_count = sum(1 for s in unique_strings if s in cache)
    to_translate = len(unique_strings) - cached_count
    
    print(f"   Уже в кэше: {cached_count}")
    print(f"   К переводу: {to_translate}\n")
    
    if to_translate > 0:
        print("═══════════════════════════════════════════════════════════")
        print("  НАЧИНАЮ ПЕРЕВОД")
        print("═══════════════════════════════════════════════════════════\n")
        print("⚠️  Это займёт 30-60 минут (очень много строк)")
        print("   Кэш сохраняется каждые 50 строк - можно прервать и продолжить.\n")
        
        for i, text in enumerate(unique_strings, 1):
            # Прогресс
            print(f"[{i}/{len(unique_strings)}] ", end='', flush=True)
            
            # Превью (40 символов)
            preview = text[:40].replace('\n', ' ')
            print(f"{preview}... ", end='', flush=True)
            
            # Переводим
            translate_with_fallback(text, cache, translator)
            
            # Статус
            if text in cache:
                print("✓")
            
            # Сохраняем кэш каждые 50 строк
            if i % 50 == 0:
                save_cache(cache, cache_file)
                print(f"\n   💾 Кэш сохранён ({len(cache)} строк)\n")
        
        print()
    
    save_cache(cache, cache_file)
    
    output_file = output_dir / "objects_dict.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)
    
    print("═══════════════════════════════════════════════════════════")
    print("  СТАТИСТИКА")
    print("═══════════════════════════════════════════════════════════\n")
    print(f"  Всего обработано:     {STATS['total']}")
    print(f"  Переведено:           {STATS['translated']}")
    print(f"  Из кэша:              {STATS['cached']}")
    print(f"  Ошибок:               {STATS['errors']}")
    print(f"  Fallback→deep:        {STATS['fallback_to_deep']}")
    print()
    print(f"📦 Результат: {output_file}")
    print()
    print("✅ ГОТОВО!")
    print("═══════════════════════════════════════════════════════════\n")
    
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️ Прервано. Кэш сохранён.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

