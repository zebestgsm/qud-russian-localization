#!/usr/bin/env python3
"""
Извлекает ВСЕ переводимые строки из XML-файлов Caves of Qud.
Сохраняет в JSON с сохранением плейсхолдеров.
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# Атрибуты, которые нужно переводить
TRANSLATABLE_ATTRS = {
    "DisplayText", "Title", "Name", "Description", "Short", "Long",
    "Text", "Label", "Value", "TinkerDisplayName", "DisplayName",
    "ItemName", "BookTitle", "BookName", "ConversationText"
}

# Регулярка для поиска плейсхолдеров {{...}}, {variable}, &y, &#249; и т.п.
PLACEHOLDER_RE = re.compile(r"\{\{[^}]+\}\}|\{[^}]+\}|&[a-zA-Z#0-9]+;?")
COLOR_CODE_RE = re.compile(r"&[a-zA-Z]")

def looks_translatable(text):
    """Проверяет, нужно ли переводить строку."""
    if not text or not text.strip():
        return False
    text = text.strip()
    # Пропускаем чистые числа/символы
    if re.fullmatch(r"[\d\s\W_]+", text, flags=re.UNICODE):
        return False
    # Должна содержать хотя бы одну английскую букву
    if not re.search(r"[A-Za-z]", text):
        return False
    # Пропускаем ID-шники и технические строки
    if len(text) < 3 or text.isupper() and len(text.split()) == 1:
        return False
    return True

def find_placeholders(text):
    """Находит все плейсхолдеры в тексте."""
    return sorted(set(m.group(0) for m in PLACEHOLDER_RE.finditer(text)))

def clean_xml(xml_path):
    """Очищает XML от невалидных символов."""
    with open(xml_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Удаляем невалидные XML character references
    invalid_chars = r'&#x[0-8BbCcEeFf];|&#x1[0-9A-Fa-f];|&#[0-8];|&#1[0-9];|&#2[0-9];|&#3[01];'
    content = re.sub(invalid_chars, '', content)
    
    return content

def extract_from_xml(xml_path):
    """Извлекает переводимые строки из XML-файла."""
    results = []
    try:
        cleaned_xml = clean_xml(xml_path)
        root = ET.fromstring(cleaned_xml)
        
        for elem in root.iter():
            # Атрибуты
            for attr, val in elem.attrib.items():
                if attr in TRANSLATABLE_ATTRS and looks_translatable(val):
                    results.append({
                        "source": val.strip(),
                        "target": "",  # Будет заполнено при переводе
                        "context": f"{os.path.basename(xml_path)}:{elem.tag}@{attr}",
                        "placeholders": find_placeholders(val)
                    })
            
            # Текст внутри тегов
            if elem.text and looks_translatable(elem.text):
                text = elem.text.strip()
                results.append({
                    "source": text,
                    "target": "",
                    "context": f"{os.path.basename(xml_path)}:{elem.tag}",
                    "placeholders": find_placeholders(text)
                })
    
    except ET.ParseError as e:
        print(f"[ERROR] XML parse error in {xml_path}: {e}", file=sys.stderr)
    except Exception as e:
        print(f"[ERROR] Failed to process {xml_path}: {e}", file=sys.stderr)
    
    return results

def main():
    # Путь к Base
    base_dir = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Caves of Qud\CoQ_Data\StreamingAssets\Base")
    
    # Приоритетные файлы для перевода
    priority_files = [
        "Books.xml",
        "Conversations.xml",
        "Quests.xml",
        "Manual.xml",
        "Mutations.xml",
        "Skills.xml",
        "EmbarkModules.xml",
        "Options.xml",
        "Commands.xml",
        "ObjectBlueprints.xml",
    ]
    
    all_strings = []
    seen = set()  # Дедупликация
    
    print("🔍 Извлекаю строки из XML-файлов...")
    
    for filename in priority_files:
        xml_path = base_dir / filename
        if not xml_path.exists():
            print(f"[SKIP] {filename} не найден")
            continue
        
        print(f"  📄 {filename}...", end=" ")
        strings = extract_from_xml(xml_path)
        
        # Дедупликация по source
        new_count = 0
        for item in strings:
            key = item["source"]
            if key not in seen:
                seen.add(key)
                all_strings.append(item)
                new_count += 1
        
        print(f"{new_count} новых строк")
    
    # Также сканируем подпапки ObjectBlueprints/
    obj_dir = base_dir / "ObjectBlueprints"
    if obj_dir.exists():
        print(f"  📁 ObjectBlueprints/*...", end=" ")
        obj_count = 0
        for xml_file in obj_dir.glob("*.xml"):
            strings = extract_from_xml(xml_file)
            for item in strings:
                key = item["source"]
                if key not in seen:
                    seen.add(key)
                    all_strings.append(item)
                    obj_count += 1
        print(f"{obj_count} новых строк")
    
    # Сохраняем результат
    output_dir = Path(r"C:\Users\vvff4\Desktop\SteamWorkshopUploader\tools\qud_ru\extracted")
    output_dir.mkdir(exist_ok=True)
    
    output_file = output_dir / "all_strings.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_strings, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Извлечено {len(all_strings)} уникальных строк")
    print(f"📦 Сохранено в: {output_file}")
    
    # Статистика
    with_placeholders = sum(1 for s in all_strings if s["placeholders"])
    print(f"📊 Строк с плейсхолдерами: {with_placeholders}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

