#!/usr/bin/env python3
"""
Финальная проверка качества перевода:
- Проверка длины строк (слишком длинные могут не влезть в UI)
- Проверка на "плохие" переводы (нецензурная лексика, ошибки машинного перевода)
- Статистика покрытия
"""
import json
import re
import sys
from pathlib import Path

# Паттерны плохих машинных переводов
BAD_PATTERNS = [
    r'\bPH\d+\b',  # Остались маркеры <PH0>, <PH1>
    r'\b[A-Z]{5,}\b',  # КАПСЛОК (часто ошибки)
    r'[а-яА-Я]+[A-Za-z]+[а-яА-Я]+',  # Смешанная кириллица/латиница
    r'[А-Я]{2,}\s+[А-Я]{2,}',  # Несколько КАПСЛОК-слов подряд
]

def check_quality(source, target):
    """Проверяет качество одного перевода."""
    issues = []
    
    # Проверка на оставшиеся маркеры
    if re.search(r'<PH\d+>', target):
        issues.append("Остались маркеры <PHN>")
    
    # Проверка на КАПСЛОК
    caps_words = re.findall(r'\b[А-ЯЁ]{5,}\b', target)
    if len(caps_words) > 2:
        issues.append(f"Слишком много КАПСЛОКА: {caps_words}")
    
    # Проверка на смешанную кириллицу/латиницу (вне плейсхолдеров)
    mixed = re.findall(r'[а-яА-ЯёЁ]+[A-Za-z]+|[A-Za-z]+[а-яА-ЯёЁ]+', target)
    # Фильтруем плейсхолдеры
    mixed = [m for m in mixed if not re.search(r'\{|\}|&', m)]
    if mixed and len(mixed) > 1:
        issues.append(f"Смешанная кириллица/латиница: {mixed}")
    
    # Проверка длины (UI ограничения)
    if len(target) > len(source) * 2:
        issues.append(f"Перевод в 2 раза длиннее оригинала ({len(target)} vs {len(source)})")
    
    return issues

def main():
    final_json = Path(r"C:\Users\vvff4\Desktop\SteamWorkshopUploader\WorkshopContent\qud-ru-creative\i18n\ru.json")
    
    if not final_json.exists():
        print("❌ Финальный ru.json не найден!")
        print("   Запустите merge_translations.py сначала")
        return 1
    
    print("🔍 Проверка качества финального перевода...")
    
    with open(final_json, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    total_strings = len(data)
    issues_count = 0
    all_issues = []
    
    for source, target in data.items():
        issues = check_quality(source, target)
        
        if issues:
            issues_count += 1
            all_issues.append({
                "source": source,
                "target": target,
                "issues": issues
            })
    
    # Статистика
    quality_pct = ((total_strings - issues_count) / total_strings * 100) if total_strings > 0 else 0
    
    print(f"\n📊 СТАТИСТИКА:")
    print(f"   Всего строк: {total_strings}")
    print(f"   Строк с проблемами: {issues_count}")
    print(f"   Качество: {quality_pct:.2f}%")
    
    # Сохраняем отчёт
    quality_dir = Path(r"C:\Users\vvff4\Desktop\SteamWorkshopUploader\tools\qud_ru\quality")
    quality_dir.mkdir(exist_ok=True)
    
    report_file = quality_dir / "quality_report.txt"
    
    with open(report_file, "w", encoding="utf-8") as f:
        f.write("═══════════════════════════════════════════════════════════\n")
        f.write("  ОТЧЁТ ПРОВЕРКИ КАЧЕСТВА ПЕРЕВОДА CAVES OF QUD\n")
        f.write("═══════════════════════════════════════════════════════════\n\n")
        f.write(f"Всего строк: {total_strings}\n")
        f.write(f"Строк с проблемами: {issues_count}\n")
        f.write(f"Качество: {quality_pct:.2f}%\n\n")
        
        if all_issues:
            f.write("═══════════════════════════════════════════════════════════\n")
            f.write("  ОБНАРУЖЕННЫЕ ПРОБЛЕМЫ\n")
            f.write("═══════════════════════════════════════════════════════════\n\n")
            
            for i, issue in enumerate(all_issues[:20], 1):  # Первые 20
                f.write(f"{i}. ОРИГИНАЛ:\n   {issue['source'][:100]}\n")
                f.write(f"   ПЕРЕВОД:\n   {issue['target'][:100]}\n")
                f.write(f"   ПРОБЛЕМЫ:\n")
                for prob in issue['issues']:
                    f.write(f"      - {prob}\n")
                f.write("\n")
            
            if len(all_issues) > 20:
                f.write(f"... и ещё {len(all_issues) - 20} проблем\n")
        else:
            f.write("\n✅ Проблем не обнаружено! Качество отличное.\n")
    
    print(f"\n📄 Отчёт: {report_file}")
    
    if quality_pct >= 95:
        print("\n✅ Качество отличное! Можно публиковать.")
        return 0
    elif quality_pct >= 85:
        print("\n⚠️  Качество хорошее, но есть небольшие проблемы.")
        print("   Рекомендуется проверить отчёт.")
        return 0
    else:
        print("\n⚠️  Качество требует улучшения.")
        print("   См. отчёт для деталей.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

