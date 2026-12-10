#!/usr/bin/env python3
"""Validate the practice exams in exams/*.py and write data/exams/<id>.json + diagrams/exams/*.excalidraw.

Each exam module defines
  EXAM = {"id": "practice-1", "title": ..., "kind": ..., "minutes": 240, "questions": [...]}
  def scenes():   return {"P1-q13": Scene, ...}          # figures, drawn with scripts/excal.py
  def computed(): return {13: 0, 17: 1, ...}             # question number -> option index, computed
                                                          # from the same data that draws the figure
A question is {"points": 3|4, "topic": <topic key>, "blocks": [...], "options": [4 strings],
               "answer": int, "why": str, "calc": bool (true for calculation/algorithm questions)}
Blocks: {"t": "b"|"p", "text"}, {"t": "code", "text"}, {"t": "svg", "scene": name},
        {"t": "table", "rows": [[...]]}, {"t": "ol", "items": [[lead, rest], ...]}.

Usage:  python3 scripts/exams.py [--check]
Then render the figures (python3 scripts/render_server.py) and run python3 scripts/build.py.
"""
import collections, importlib.util, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
TOPICS = ["intro", "system-models", "object-based", "components-web", "time-coordination", "replication",
          "mobile-ubicomp", "comm-paradigms", "p2p", "paxos-transactions", "multimedia", "web-cloud-iot", "assignments"]
GRADES = [[85, "A"], [77, "B"], [66, "C"], [58, "D"], [50, "E"], [0, "F"]]


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def check_exam(name, mod):
    problems = []
    ex = getattr(mod, "EXAM", None)
    if not ex: return [f"{name}: no EXAM"], None, {}
    sc = mod.scenes() if hasattr(mod, "scenes") else {}
    comp = mod.computed() if hasattr(mod, "computed") else {}
    qs = ex.get("questions", [])
    external = bool(ex.get("external"))   # extra sets on the topics of other universities' exams: any length, any lectures
    if external and not ex.get("source"): problems.append(f"{name}: external sets need a source")
    if not external and len(qs) != 30: problems.append(f"{name}: {len(qs)} questions, expected 30")
    pts = [q.get("points") for q in qs]
    if any(p not in (3, 4) for p in pts): problems.append(f"{name}: every question is worth 3 or 4 points")
    if not external and (sum(p or 0 for p in pts) != 100 or pts.count(4) != 10 or pts.count(3) != 20):
        problems.append(f"{name}: points must be 20 x 3 + 10 x 4 = 100 (got {pts.count(3)} x 3, {pts.count(4)} x 4, sum {sum(p or 0 for p in pts)})")
    used_scenes = set()
    for i, q in enumerate(qs, 1):
        w = f"{name} Q{i}"
        if q.get("topic") not in TOPICS: problems.append(f"{w}: topic {q.get('topic')!r} not in {TOPICS}")
        opts = q.get("options", [])
        if len(opts) != 4 or len(set(opts)) != 4: problems.append(f"{w}: needs 4 distinct options")
        if not isinstance(q.get("answer"), int) or not 0 <= q["answer"] < len(opts): problems.append(f"{w}: answer must index into options")
        if not q.get("why"): problems.append(f"{w}: missing why")
        if not q.get("blocks") or q["blocks"][0].get("t") != "b": problems.append(f"{w}: blocks must start with a 'b' (question text) block")
        for b in q.get("blocks", []):
            if b.get("t") == "svg":
                used_scenes.add(b.get("scene"))
                if b.get("scene") not in sc: problems.append(f"{w}: scene {b.get('scene')!r} not returned by scenes()")
            elif b.get("t") not in ("b", "p", "code", "table", "ol"): problems.append(f"{w}: unknown block type {b.get('t')!r}")
        if q.get("calc") and i not in comp: problems.append(f"{w}: calc question has no computed() entry")
        if i in comp and comp[i] != q.get("answer"):
            problems.append(f"{w}: answer key {q.get('answer')} != computed {comp[i]} (option '{opts[comp[i]] if isinstance(comp[i], int) and comp[i] < len(opts) else comp[i]}')")
    for s in sorted(set(sc) - used_scenes): problems.append(f"{name}: scene {s} is never used")
    for s, scene in sc.items(): problems += scene.check(s)
    pos = collections.Counter(q.get("answer") for q in qs)
    lo, hi = (4, 11) if len(qs) >= 30 else (max(1, len(qs) // 8), max(2, len(qs) // 2))
    if any(pos.get(k, 0) < lo or pos.get(k, 0) > hi for k in range(4)):
        problems.append(f"{name}: correct answers by position {dict(sorted(pos.items()))}; keep each position between {lo} and {hi} (options are not shuffled)")
    topics = collections.Counter(q.get("topic") for q in qs)
    missing = [] if external else [t for t in TOPICS[:-1] if not topics.get(t)]
    if missing: problems.append(f"{name}: no question on {missing}")
    return problems, ex, sc


def main(argv):
    only_check = "--check" in argv
    files = [f for f in sorted((ROOT / "exams").glob("*.py")) if not f.name.startswith("_")]
    problems, ok = [], []
    for f in files:
        try: mod = load(f)
        except Exception as e: problems.append(f"{f.name}: does not load: {e!r}"); continue
        p, ex, sc = check_exam(f.name, mod)
        problems += p
        if ex: ok.append((f, ex, sc))
    for p in problems: print("PROBLEM", p)
    print(f"{len(ok)} exams, {sum(len(e['questions']) for _, e, _ in ok)} questions, {sum(len(s) for _, _, s in ok)} figures")
    if only_check: return 1 if problems else 0
    (ROOT / "data/exams").mkdir(parents=True, exist_ok=True); (ROOT / "diagrams/exams").mkdir(parents=True, exist_ok=True)
    for f, ex, sc in ok:
        out = {k: v for k, v in ex.items() if k != "questions"}
        out.setdefault("minutes", 240); out.setdefault("grades", GRADES)
        out["questions"] = [{"n": i, "points": q["points"], "topic": q["topic"], "blocks": q["blocks"], "options": q["options"],
                             "answer": q["answer"], "why": q["why"], "sure": q.get("sure", True)} for i, q in enumerate(ex["questions"], 1)]
        (ROOT / "data/exams" / f"{ex['id']}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
        for name, scene in sc.items():
            (ROOT / "diagrams/exams" / f"{name}.excalidraw").write_text(json.dumps(scene.document(), indent=1))
    print("wrote data/exams/*.json and diagrams/exams/*.excalidraw")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
