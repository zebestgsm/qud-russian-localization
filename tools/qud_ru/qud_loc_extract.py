import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

TRANSLATABLE_ATTRS = {
    "DisplayText",
    "Title",
    "Name",
    "Description",
    "Short",
    "Long",
    "Text",
    "Label",
    "Value",
    "TinkerDisplayName",
}

PLACEHOLDER_RE = re.compile(r"\{\{[^}]+\}\}|\{[^}]+\}")


def looks_translatable(s: str) -> bool:
    if s is None:
        return False
    s = s.strip()
    if not s:
        return False
    if re.fullmatch(r"[\d\s\W_]+", s, flags=re.UNICODE):
        return False
    return bool(re.search(r"[A-Za-z]", s))


def find_placeholders(s: str):
    return sorted(set(m.group(0) for m in PLACEHOLDER_RE.finditer(s)))


def clean_xml(xml_path: str):
    """Очищает XML от невалидных символов."""
    with open(xml_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Удаляем невалидные XML character references
    invalid_chars = r'&#x[0-8BbCcEeFf];|&#x1[0-9A-Fa-f];|&#[0-8];|&#1[0-9];|&#2[0-9];|&#3[01];'
    content = re.sub(invalid_chars, '', content)
    
    return content


def iter_xml_strings(xml_path: str):
    try:
        cleaned_xml = clean_xml(xml_path)
        root = ET.fromstring(cleaned_xml)
    except ET.ParseError as e:
        raise RuntimeError(f"XML parse error in {xml_path}: {e}")
    for elem in root.iter():
        for attr, val in elem.attrib.items():
            if attr in TRANSLATABLE_ATTRS and looks_translatable(val):
                yield {
                    "kind": "xml-attr",
                    "file": xml_path,
                    "tag": elem.tag,
                    "attr": attr,
                    "text": val,
                    "placeholders": find_placeholders(val),
                }

        if elem.text and looks_translatable(elem.text):
            text = elem.text.strip()
            yield {
                "kind": "xml-text",
                "file": xml_path,
                "tag": elem.tag,
                "attr": None,
                "text": text,
                "placeholders": find_placeholders(text),
            }


def main():
    ap = argparse.ArgumentParser(
        description="Extract EN strings from Caves of Qud StreamingAssets/Base XML into JSONL template."
    )
    ap.add_argument("--base", required=True, help="Path to CoQ_Data/StreamingAssets/Base")
    ap.add_argument("--out", required=True, help="Output JSONL path")
    ap.add_argument(
        "--files",
        nargs="*",
        default=[
            "EmbarkModules.xml",
            "Options.xml",
            "Commands.xml",
            "Quests.xml",
            "Conversations.xml",
            "Manual.xml",
        ],
        help="Base-relative XML files to scan",
    )
    args = ap.parse_args()

    base = os.path.abspath(args.base)
    out_path = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    total = 0
    dedupe = set()

    with open(out_path, "w", encoding="utf-8") as f:
        for rel in args.files:
            path = os.path.join(base, rel)
            if not os.path.isfile(path):
                print(f"[WARN] Missing: {path}", file=sys.stderr)
                continue
            for rec in iter_xml_strings(path):
                key = (rec["kind"], rec["file"], rec["tag"], rec["attr"], rec["text"])
                if key in dedupe:
                    continue
                dedupe.add(key)
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                total += 1

    print(f"Wrote {total} entries -> {out_path}")


if __name__ == "__main__":
    main()

