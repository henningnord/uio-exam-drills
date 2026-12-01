#!/usr/bin/env python3
"""Collect the per-lecture study guides in guides/*.py.

Each guide module defines
  GUIDE  = {"topic": ..., "summary": ..., "sections": [...], "remember": [...]}
  def scenes(): return {"L05-vector-clocks": Scene, ...}
A section is {"title", "text", "points": [...], "scene": <scene name or None>, "steps": [caption per step]}.

Usage:
  python3 scripts/guides.py            # check layout + write diagrams/guides/*.excalidraw and data/guides.json
  python3 scripts/guides.py --check    # only report problems
Afterwards render the SVGs with: python3 scripts/render_server.py
"""
import importlib.util, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
TOPICS = ["intro", "system-models", "object-based", "components-web", "time-coordination", "replication",
          "mobile-ubicomp", "comm-paradigms", "p2p", "paxos-transactions", "multimedia", "web-cloud-iot", "assignments"]


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def main(argv):
    only_check = "--check" in argv
    guides, problems, all_scenes = {}, [], {}
    files = sorted((ROOT / "guides").glob("*.py"))
    for f in files:
        try: mod = load(f)
        except Exception as e: problems.append(f"{f.name}: does not load: {e!r}"); continue
        g, scenes = getattr(mod, "GUIDE", None), (mod.scenes() if hasattr(mod, "scenes") else {})
        if not g or g.get("topic") not in TOPICS: problems.append(f"{f.name}: GUIDE.topic must be one of {TOPICS}"); continue
        for k in ["summary", "sections", "remember"]:
            if k not in g: problems.append(f"{f.name}: GUIDE is missing '{k}'")
        for name, sc in scenes.items():
            if name in all_scenes: problems.append(f"{f.name}: scene name {name} is used twice")
            all_scenes[name] = sc
            problems += sc.check(name)
        for i, sec in enumerate(g.get("sections", [])):
            where = f"{f.name} section {i + 1} ({sec.get('title', '?')})"
            for k in ["title", "text"]:
                if not sec.get(k): problems.append(f"{where}: missing {k}")
            name = sec.get("scene")
            if name:
                if name not in scenes: problems.append(f"{where}: scene '{name}' is not returned by scenes()"); continue
                n, caps = scenes[name].steps(), sec.get("steps", [])
                if n != len(caps): problems.append(f"{where}: scene has {n} steps but {len(caps)} captions")
        guides[g["topic"]] = g
    for p in problems: print("PROBLEM", p)
    print(f"{len(guides)} guides, {len(all_scenes)} scenes, {sum(s.steps() for s in all_scenes.values())} animation steps")
    if only_check: return 1 if problems else 0
    out = ROOT / "diagrams" / "guides"; out.mkdir(parents=True, exist_ok=True)
    for name, sc in all_scenes.items():
        (out / f"{name}.excalidraw").write_text(json.dumps(sc.document(), indent=1))
    ordered = {t: guides[t] for t in TOPICS if t in guides}
    (ROOT / "data" / "guides.json").write_text(json.dumps(ordered, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {len(all_scenes)} scenes to diagrams/guides/ and data/guides.json")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
