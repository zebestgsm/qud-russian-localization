#!/usr/bin/env python3
"""
Создаёт глоссарий уникальных терминов Caves of Qud для консистентности перевода.
Извлекает: имена собственные, названия фракций, предметов, мутаций и т.п.
"""
import json
import re
import sys
from pathlib import Path
from collections import Counter

# Известные термины Qud (для приоритета)
KNOWN_TERMS = {
    "Qud", "Eater", "Mechanimist", "Putus Templar", "Baetyl", "Argent Father",
    "Resheph", "Shekhinah", "Dagon", "Carthax", "Bel", "Nisroch",
    "Starsong", "Sky-Bear", "Joppa", "Grit Gate", "Six Day Stilt",
    "True Kin", "Mutant", "Snapjaw", "Goatfolk", "Consortium",
    "Bethesda Susa", "Chrome Pyramid", "Spindle", "Sultan",
    "Livid Outcrop", "Asphalt Mines", "Red Rock"
}

def extract_proper_nouns(text):
    """Извлекает имена собственные (слова с заглавной буквы)."""
    # Исключаем начало предложений
    words = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
    return [w for w in words if len(w) > 2]

def extract_compound_terms(text):
    """Извлекает составные термины (Type-Name, Name of Place и т.п.)."""
    patterns = [
        r'\b[A-Z][a-z]+\s+of\s+[A-Z][a-z]+\b',  # "Song of Sky"
        r'\b[A-Z][a-z]+-[A-Z][a-z]+\b',          # "Sky-Bear"
        r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b'         # "True Kin"
    ]
    
    terms = []
    for pattern in patterns:
        terms.extend(re.findall(pattern, text))
    
    return terms

def main():
    translated_dir = Path(r"C:\Users\vvff4\Desktop\SteamWorkshopUploader\tools\qud_ru\translated")
    
    if not translated_dir.exists():
        print("❌ Папка translated/ не найдена!")
        return 1
    
    print("📚 Создаю глоссарий терминов...")
    
    dict_files = list(translated_dir.glob("*_dict.json"))
    
    if not dict_files:
        print("❌ Не найдено словарей!")
        return 1
    
    all_terms = Counter()
    term_translations = {}
    
    for dict_file in dict_files:
        print(f"   📖 {dict_file.name}...")
        
        with open(dict_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        for source, target in data.items():
            # Извлекаем термины
            proper_nouns = extract_proper_nouns(source)
            compounds = extract_compound_terms(source)
            
            for term in proper_nouns + compounds:
                all_terms[term] += 1
                
                # Сохраняем перевод
                if term not in term_translations:
                    # Пытаемся найти перевод термина в переведённой строке
                    term_translations[term] = {
                        "ru": [],
                        "contexts": []
                    }
                
                term_translations[term]["contexts"].append({
                    "en": source,
                    "ru": target
                })
    
    # Фильтруем: только частые термины (>2 упоминаний)
    frequent_terms = {term: count for term, count in all_terms.items() if count > 2}
    
    # Приоритет известным терминам Qud
    priority_terms = {term: count for term, count in all_terms.items() if term in KNOWN_TERMS}
    
    print(f"\n📊 Статистика:")
    print(f"   Всего терминов: {len(all_terms)}")
    print(f"   Частых (>2): {len(frequent_terms)}")
    print(f"   Известных Qud-терминов: {len(priority_terms)}")
    
    # Сохраняем глоссарий
    glossary_dir = Path(r"C:\Users\vvff4\Desktop\SteamWorkshopUploader\tools\qud_ru\glossary")
    glossary_dir.mkdir(exist_ok=True)
    
    # Основной глоссарий (частые термины)
    glossary_file = glossary_dir / "qud_terms.json"
    glossary_data = {
        "frequent_terms": [
            {
                "term": term,
                "count": count,
                "suggested_ru": "",  # Заполнится при ручной проверке
                "contexts": term_translations.get(term, {}).get("contexts", [])[:3]
            }
            for term, count in sorted(frequent_terms.items(), key=lambda x: x[1], reverse=True)
        ],
        "priority_terms": [
            {
                "term": term,
                "count": count,
                "suggested_ru": "",
                "contexts": term_translations.get(term, {}).get("contexts", [])[:3]
            }
            for term, count in sorted(priority_terms.items(), key=lambda x: x[1], reverse=True)
        ]
    }
    
    with open(glossary_file, "w", encoding="utf-8") as f:
        json.dump(glossary_data, f, ensure_ascii=False, indent=2)
    
    # Человекочитаемый глоссарий
    glossary_txt = glossary_dir / "qud_terms.txt"
    with open(glossary_txt, "w", encoding="utf-8") as f:
        f.write("═══════════════════════════════════════════════════════════\n")
        f.write("  ГЛОССАРИЙ ТЕРМИНОВ CAVES OF QUD\n")
        f.write("  Для ручной проверки и обеспечения консистентности\n")
        f.write("═══════════════════════════════════════════════════════════\n\n")
        
        f.write("🔥 ПРИОРИТЕТНЫЕ ТЕРМИНЫ (известные из Qud):\n")
        f.write("─" * 60 + "\n")
        for item in glossary_data["priority_terms"][:20]:
            f.write(f"\n• {item['term']} ({item['count']} упоминаний)\n")
            if item['contexts']:
                ctx = item['contexts'][0]
                f.write(f"  EN: {ctx['en'][:80]}...\n")
                f.write(f"  RU: {ctx['ru'][:80]}...\n")
        
        f.write("\n\n📊 ЧАСТЫЕ ТЕРМИНЫ (>2 упоминаний):\n")
        f.write("─" * 60 + "\n")
        for item in glossary_data["frequent_terms"][:30]:
            f.write(f"\n• {item['term']} ({item['count']} упоминаний)\n")
    
    print(f"\n✅ Глоссарий создан:")
    print(f"   {glossary_file}")
    print(f"   {glossary_txt}")
    print(f"\n💡 Откройте {glossary_txt.name} для ручной проверки терминов")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

