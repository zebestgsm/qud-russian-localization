#!/usr/bin/env python3
"""
Универсальный переводчик для XML-файлов Caves of Qud.
Использует googletrans с защитой плейсхолдеров.
"""
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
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

TRANSLATABLE_ATTRS = {
    "DisplayText", "Title", "Name", "Description", "Short", "Long",
    "Text", "Label", "Value", "TinkerDisplayName", "DisplayName"
}

PLACEHOLDER_RE = re.compile(r'(\{\{[^}]+\}\}|\{[^}]+\}|&[a-zA-Z#0-9]+;?|\[\[[^\]]+\]\])')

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
    return translated

def translate_text(text, translator, cache, src='en', dest='ru', max_retries=3, use_deep=False):
    """Переводит один текст с использованием кэша."""
    if text in cache:
        return cache[text]
    
    for attempt in range(max_retries):
        try:
            protected, placeholders = protect_placeholders(text)
            
            if HAS_GOOGLETRANS and not use_deep:
                translation = translator.translate(protected, src=src, dest=dest)
                
                # Проверяем валидность ответа
                if translation and hasattr(translation, 'text') and translation.text:
                    translated = translation.text
                else:
                    raise ValueError("Empty translation response")
            elif HAS_DEEP_TRANSLATOR:
                deep_trans = DeepGoogleTranslator(source=src, target=dest)
                translated = deep_trans.translate(protected)
                if not translated:
                    raise ValueError("Empty translation from deep-translator")
            else:
                translated = protected
            
            final = restore_placeholders(translated, placeholders)
            cache[text] = final
            time.sleep(0.3 if not use_deep else 0.15)
            return final
        
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(0.5 * (attempt + 2))  # Увеличиваем задержку
            else:
                print(f"[ERROR] Не удалось перевести после {max_retries} попыток: {text[:50]}... | {e}", file=sys.stderr)
                cache[text] = text
                return text

def clean_xml(xml_path):
    """Очищает XML от невалидных символов."""
    with open(xml_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Удаляем невалидные XML character references (&#x0; - &#x1F; кроме TAB/LF/CR)
    invalid_chars = r'&#x[0-8BbCcEeFf];|&#x1[0-9A-Fa-f];|&#[0-8];|&#1[0-9];|&#2[0-9];|&#3[01];'
    content = re.sub(invalid_chars, '', content)
    
    return content

def extract_strings(xml_path):
    """Извлекает все переводимые строки из XML."""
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
        print(f"[ERROR] {xml_path}: {e}", file=sys.stderr)
    
    return list(dict.fromkeys(strings))

def main(xml_filename, output_name):
    if not HAS_GOOGLETRANS and not HAS_DEEP_TRANSLATOR:
        print("❌ Переводчик не установлен! Запустите: pip install googletrans==4.0.0-rc1 deep-translator")
        return 1
    
    xml_path = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Caves of Qud\CoQ_Data\StreamingAssets\Base") / xml_filename
    
    if not xml_path.exists():
        print(f"❌ Файл не найден: {xml_path}")
        return 1
    
    print(f"📖 Извлекаю строки из {xml_filename}...")
    strings = extract_strings(xml_path)
    print(f"   Найдено: {len(strings)} уникальных строк")
    
    if len(strings) == 0:
        print("⚠️ Нет строк для перевода!")
        return 0
    
    print("\n🔄 Начинаю перевод...")
    if HAS_GOOGLETRANS:
        translator = GoogleTranslator()
    else:
        translator = None
    cache = {}
    use_deep = not HAS_GOOGLETRANS  # Если нет googletrans, используем deep
    
    for i, text in enumerate(strings, 1):
        progress = f"{i}/{len(strings)}"
        print(f"   {progress}", end="\r")
        translate_text(text, translator, cache, use_deep=use_deep)
    
    print(f"\n✅ Переведено: {len(cache)} строк")
    
    output_dir = Path(r"C:\Users\vvff4\Desktop\SteamWorkshopUploader\tools\qud_ru\translated")
    output_dir.mkdir(exist_ok=True)
    
    output_file = output_dir / f"{output_name}_dict.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)
    
    print(f"📦 Сохранено: {output_file}")
    return 0

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: translate_generic.py <xml_filename> <output_name>")
        sys.exit(1)
    
    sys.exit(main(sys.argv[1], sys.argv[2]))

