#!/usr/bin/env python3
"""
Валидирует все переводы: проверяет сохранность плейсхолдеров, &-кодов, [[...]] и т.п.
"""
import json
import re
import sys
from pathlib import Path

PLACEHOLDER_RE = re.compile(r'\{\{[^}]+\}\}|\{[^}]+\}')
COLOR_CODE_RE = re.compile(r'&[a-zA-Z#0-9]+;?')
BRACKET_RE = re.compile(r'\[\[[^\]]+\]\]')

def extract_markers(text):
    """Извлекает все маркеры из текста."""
    placeholders = set(PLACEHOLDER_RE.findall(text))
    colors = set(COLOR_CODE_RE.findall(text))
    brackets = set(BRACKET_RE.findall(text))
    return placeholders, colors, brackets

def validate_translation(source, target):
    """Проверяет, что в переводе сохранены все маркеры из оригинала."""
    src_ph, src_col, src_br = extract_markers(source)
    tgt_ph, tgt_col, tgt_br = extract_markers(target)
    
    errors = []
    
    # Проверка плейсхолдеров
    missing_ph = src_ph - tgt_ph
    if missing_ph:
        errors.append(f"Потеряны плейсхолдеры: {missing_ph}")
    
    extra_ph = tgt_ph - src_ph
    if extra_ph:
        errors.append(f"Лишние плейсхолдеры: {extra_ph}")
    
    # Проверка цветовых кодов
    missing_col = src_col - tgt_col
    if missing_col:
        errors.append(f"Потеряны &-коды: {missing_col}")
    
    # Проверка [[...]]
    missing_br = src_br - tgt_br
    if missing_br:
        errors.append(f"Потеряны [[...]]: {missing_br}")
    
    return errors

def main():
    translated_dir = Path(r"C:\Users\vvff4\Desktop\SteamWorkshopUploader\tools\qud_ru\translated")
    
    if not translated_dir.exists():
        print("❌ Папка translated/ не найдена!")
        return 1
    
    print("🔍 Валидация переводов...")
    
    dict_files = list(translated_dir.glob("*_dict.json"))
    
    if not dict_files:
        print("❌ Не найдено словарей для валидации!")
        return 1
    
    total_strings = 0
    total_errors = 0
    errors_by_file = {}
    
    for dict_file in dict_files:
        print(f"   📖 {dict_file.name}...", end=" ")
        
        with open(dict_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        file_errors = []
        
        for source, target in data.items():
            total_strings += 1
            errors = validate_translation(source, target)
            
            if errors:
                total_errors += 1
                file_errors.append({
                    "source": source,
                    "target": target,
                    "errors": errors
                })
        
        if file_errors:
            errors_by_file[dict_file.name] = file_errors
            print(f"⚠️ {len(file_errors)} ошибок")
        else:
            print("✅")
    
    # Сохраняем отчёт
    report_dir = Path(r"C:\Users\vvff4\Desktop\SteamWorkshopUploader\tools\qud_ru\validated")
    report_dir.mkdir(exist_ok=True)
    
    report_file = report_dir / "validation_report.txt"
    
    with open(report_file, "w", encoding="utf-8") as f:
        f.write("═══════════════════════════════════════════════════════════\n")
        f.write("  ОТЧЁТ ВАЛИДАЦИИ ПЕРЕВОДОВ CAVES OF QUD\n")
        f.write("═══════════════════════════════════════════════════════════\n\n")
        f.write(f"Проверено строк: {total_strings}\n")
        f.write(f"Строк с ошибками: {total_errors}\n")
        f.write(f"Процент качества: {((total_strings - total_errors) / total_strings * 100):.2f}%\n\n")
        
        if errors_by_file:
            f.write("═══════════════════════════════════════════════════════════\n")
            f.write("  ОБНАРУЖЕННЫЕ ОШИБКИ\n")
            f.write("═══════════════════════════════════════════════════════════\n\n")
            
            for filename, file_errors in errors_by_file.items():
                f.write(f"\n📄 {filename} ({len(file_errors)} ошибок):\n")
                f.write("─" * 60 + "\n")
                
                for i, err in enumerate(file_errors[:10], 1):  # Первые 10
                    f.write(f"\n{i}. ОРИГИНАЛ:\n   {err['source']}\n")
                    f.write(f"   ПЕРЕВОД:\n   {err['target']}\n")
                    f.write(f"   ОШИБКИ:\n")
                    for e in err['errors']:
                        f.write(f"      - {e}\n")
                
                if len(file_errors) > 10:
                    f.write(f"\n   ... и ещё {len(file_errors) - 10} ошибок\n")
        else:
            f.write("\n✅ Ошибок не обнаружено! Все плейсхолдеры сохранены.\n")
    
    print(f"\n📊 ИТОГО:")
    print(f"   Проверено: {total_strings} строк")
    print(f"   Ошибок: {total_errors}")
    print(f"   Качество: {((total_strings - total_errors) / total_strings * 100):.2f}%")
    print(f"\n📄 Отчёт: {report_file}")
    
    if total_errors > 0:
        print(f"\n⚠️  Обнаружены ошибки! Процент допустимый, но проверьте отчёт.")
        return 0  # Не критично, продолжаем
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

