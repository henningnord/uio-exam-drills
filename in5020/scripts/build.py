#!/usr/bin/env python3
"""Validate the question bank and build index.html (one self-contained file, works offline).

Usage:
  python3 scripts/build.py                 # validate + write index.html
  python3 scripts/build.py --check         # validate only
  python3 scripts/build.py --fragment F    # also write F without the <html>/<head> skeleton (for hosts that add their own)
"""
import base64, collections, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPICS = ["intro", "system-models", "object-based", "components-web", "time-coordination", "replication",
          "mobile-ubicomp", "comm-paradigms", "p2p", "paxos-transactions", "multimedia", "web-cloud-iot", "assignments"]
ORIGINS, SOURCES = {"original", "reworked", "new"}, {"lecture", "group", "textbook", "assignment"}
# diagrams/<file>.svg -> key used by the page (lecture topic, or "hero" for the landing screen)
DIAGRAM_FILES = {"00_landing-hero": "hero", "L01_course-introduction": "intro", "L02_system-models": "system-models",
    "L03_object-based-distributed-systems": "object-based", "L04_component-and-web-based-systems": "components-web",
    "L05_time-and-coordination": "time-coordination", "L06_data-replication": "replication",
    "L07_mobile-and-ubiquitous-computing": "mobile-ubicomp", "L08_communication-paradigms": "comm-paradigms",
    "L09_peer-to-peer": "p2p", "L10_paxos-and-distributed-transactions": "paxos-transactions",
    "L11_distributed-multimedia-systems": "multimedia", "L12_web-cloud-iot": "web-cloud-iot", "Ass_programming-assignments": "assignments"}
# options like "All of the above" or "Both combinations in b and c" only make sense in a fixed order
REFERS_TO_OTHERS = re.compile(r"(?i:(all|none) of the (above|these))|\b(in|options?|answers?) [a-d] and [a-d]\b|\boptions? [a-d]\b")


def validate(bank):
    errs, ids = [], set()
    for i, q in enumerate(bank):
        qid = q.get("id", f"#{i}")
        for k in ["id", "topic", "origin", "source", "question", "options", "answer", "explanation"]:
            if k not in q: errs.append(f"{qid}: missing '{k}'")
        if qid in ids: errs.append(f"{qid}: duplicate id")
        ids.add(qid)
        if q.get("topic") not in TOPICS: errs.append(f"{qid}: unknown topic {q.get('topic')!r}")
        if q.get("origin") not in ORIGINS: errs.append(f"{qid}: origin must be one of {sorted(ORIGINS)}")
        if q.get("source") not in SOURCES: errs.append(f"{qid}: source must be one of {sorted(SOURCES)}")
        opts = q.get("options", [])
        if len(opts) not in (2, 4): errs.append(f"{qid}: needs 4 options (or exactly True/False)")
        if len(opts) == 2 and opts != ["True", "False"]: errs.append(f"{qid}: 2 options must be ['True', 'False']")
        if len(set(opts)) != len(opts): errs.append(f"{qid}: duplicate options")
        if not isinstance(q.get("answer"), int) or not 0 <= q["answer"] < len(opts): errs.append(f"{qid}: answer must index into options")
        if q.get("origin") == "reworked" and not q.get("basedOn"): errs.append(f"{qid}: reworked questions need basedOn")
        if q.get("origin") == "original" and not q.get("sampleNo"): errs.append(f"{qid}: original questions need sampleNo")
        if any(REFERS_TO_OTHERS.search(o) for o in opts) and q.get("shuffle", True):
            errs.append(f"{qid}: an option refers to other options, so set \"shuffle\": false")
    return errs


def clean_svg(s):
    s = re.sub(r"<defs>\s*<style>.*?</style>\s*</defs>", "", s, flags=re.S)  # font comes from fonts/Virgil.woff2
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r'(<svg[^>]*?) width="[\d.]+" height="[\d.]+"', r"\1", s, count=1)
    s = s.replace("<svg ", '<svg role="img" aria-hidden="true" ', 1)
    return re.sub(r">\s+<", "><", s).strip()


def main(argv):
    bank = json.loads((ROOT / "data/questions.json").read_text())
    errs = validate(bank)
    for e in errs: print("ERROR", e)
    c = collections.Counter(q["topic"] for q in bank)
    print(f"{len(bank)} questions · " + ", ".join(f"{t} {c[t]}" for t in TOPICS if c[t]))
    if errs: return 1
    if "--check" in argv: return 0

    diagrams = {}
    for name, key in DIAGRAM_FILES.items():
        p = ROOT / "diagrams" / f"{name}.svg"
        if p.exists(): diagrams[key] = clean_svg(p.read_text())
        else: print(f"note: {p.name} missing, that lecture shows no diagram")
    font = base64.b64encode((ROOT / "fonts/Virgil.woff2").read_bytes()).decode()
    safe = lambda obj: json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")
    page = (ROOT / "src/template.html").read_text()
    for placeholder, value in [("/*__QUESTIONS__*/[]", safe(bank)), ("/*__DIAGRAMS__*/{}", safe(diagrams)), ("/*__VIRGIL__*/", font)]:
        if placeholder not in page: print(f"ERROR template is missing {placeholder}"); return 1
        page = page.replace(placeholder, value)

    full = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>\n'
            + page + "\n</body></html>\n")
    (ROOT / "index.html").write_text(full)
    print(f"wrote index.html ({len(full) // 1024} KB)")
    if "--fragment" in argv:
        out = Path(argv[argv.index("--fragment") + 1]); out.write_text(page); print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
