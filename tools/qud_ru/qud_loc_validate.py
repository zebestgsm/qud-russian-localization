import argparse
import json
import re
import sys

PLACEHOLDER_RE = re.compile(r"\{\{[^}]+\}\}|\{[^}]+\}")


def placeholders(s: str):
    return sorted(set(m.group(0) for m in PLACEHOLDER_RE.finditer(s or "")))


def main():
    ap = argparse.ArgumentParser(
        description="Validate that translations preserve Qud placeholders ({{...}} and {...})."
    )
    ap.add_argument("--template", required=True, help="Path to template JSONL")
    ap.add_argument("--translations", required=True, help="Path to translations JSON map")
    args = ap.parse_args()

    with open(args.translations, "r", encoding="utf-8") as f:
        translations = json.load(f)

    errors = 0
    checked = 0

    with open(args.template, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            src = rec.get("text", "")
            want = placeholders(src)
            dst = translations.get(src)
            if dst is None:
                continue
            got = placeholders(dst)
            checked += 1
            if want != got:
                errors += 1
                print(
                    f"[PLACEHOLDER MISMATCH] {rec.get('file')} {rec.get('tag')} {rec.get('attr')}\n"
                    f"  SRC: {src}\n"
                    f"  DST: {dst}\n"
                    f"  want: {want}\n"
                    f"  got : {got}\n",
                    file=sys.stderr,
                )

    if errors:
        print(f"FAILED: {errors} placeholder mismatches (checked {checked}).", file=sys.stderr)
        sys.exit(2)

    print(f"OK: checked {checked} translated entries, placeholders preserved.")


if __name__ == "__main__":
    main()

import argparse
import json
import re
import sys

PLACEHOLDER_RE = re.compile(r"\{\{[^}]+\}\}|\{[^}]+\}")


def placeholders(s: str):
    return sorted(set(m.group(0) for m in PLACEHOLDER_RE.finditer(s or "")))


def main():
    ap = argparse.ArgumentParser(
        description="Validate that translations preserve Qud placeholders ({{...}} and {...})."
    )
    ap.add_argument("--template", required=True, help="Path to template JSONL (from qud_loc_extract.py)")
    ap.add_argument("--translations", required=True, help="Path to translations JSON (map: EN string -> RU string)")
    args = ap.parse_args()

    with open(args.translations, "r", encoding="utf-8") as f:
        translations = json.load(f)

    errors = 0
    checked = 0

    with open(args.template, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            src = rec.get("text", "")
            want = placeholders(src)
            dst = translations.get(src)
            if dst is None:
                continue
            got = placeholders(dst)
            checked += 1
            if want != got:
                errors += 1
                print(
                    f"[PLACEHOLDER MISMATCH] {rec.get('file')} {rec.get('tag')} {rec.get('attr')}\n"
                    f"  SRC: {src}\n"
                    f"  DST: {dst}\n"
                    f"  want: {want}\n"
                    f"  got : {got}\n",
                    file=sys.stderr,
                )

    if errors:
        print(f"FAILED: {errors} placeholder mismatches (checked {checked}).", file=sys.stderr)
        sys.exit(2)
    print(f"OK: checked {checked} translated entries, placeholders preserved.")


if __name__ == "__main__":
    main()


