import datetime, glob, re, sys

TODAY = datetime.date.today()
expired_docs, deprecated_docs = [], []

for filepath in sorted(glob.glob("docs/**/*.md", recursive=True)):
    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        content = f.read()
    match = re.match(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
    if not match:
        print(f"[ERROR] Відсутній front matter: {filepath}")
        sys.exit(1)
    meta = dict(line.split(":", 1) for line in match.group(1).splitlines() if ":" in line and not line.strip().startswith("-"))
    meta = {k.strip(): v.strip() for k, v in meta.items()}
    if meta.get("status") == "deprecated":
        deprecated_docs.append((filepath, meta.get("review_date", "")))
        continue
    if meta.get("review_date") and datetime.date.fromisoformat(meta["review_date"]) < TODAY:
        expired_docs.append((filepath, meta["review_date"]))

print(f"=== Аудит актуальності документації ({TODAY}) ===")
print(f"Задепрековані сторінки (deprecated): {len(deprecated_docs)}")
for p, d in deprecated_docs:
    print(f"  - {p} (review_date: {d})")
print(f"Прострочені сторінки (review_date < {TODAY}): {len(expired_docs)}")
sys.exit(0)
