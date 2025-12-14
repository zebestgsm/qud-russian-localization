#!/usr/bin/env python3
"""
Объединяет все переведённые словари в финальный ru.json для мода.
"""
import json
import sys
from pathlib import Path

def main():
    translated_dir = Path(r"C:\Users\vvff4\Desktop\SteamWorkshopUploader\tools\qud_ru\translated")
    
    if not translated_dir.exists():
        print("❌ Папка translated/ не найдена!")
        print("   Запустите сначала скрипты перевода (2_translate_books.bat и т.д.)")
        return 1
    
    print("🔍 Поиск переведённых словарей...")
    
    dict_files = list(translated_dir.glob("*_dict.json"))
    
    if not dict_files:
        print("❌ Не найдено ни одного словаря!")
        return 1
    
    print(f"   Найдено: {len(dict_files)} файлов")
    
    merged = {}
    total_strings = 0
    
    for dict_file in dict_files:
        print(f"   📖 {dict_file.name}...", end=" ")
        
        with open(dict_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        count = len(data)
        merged.update(data)
        total_strings += count
        
        print(f"{count} строк")
    
    print(f"\n✅ Объединено: {len(merged)} уникальных строк (всего {total_strings})")
    
    # Сохраняем в мод
    mod_i18n_dir = Path(r"C:\Users\vvff4\Desktop\SteamWorkshopUploader\WorkshopContent\qud-ru-creative\i18n")
    mod_i18n_dir.mkdir(parents=True, exist_ok=True)
    
    output_file = mod_i18n_dir / "ru.json"
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)
    
    print(f"\n📦 Сохранено в мод: {output_file}")
    print(f"\n🎮 Теперь запустите игру - все переводы будут применены!")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

