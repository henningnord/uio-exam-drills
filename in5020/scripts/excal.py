"""Tiny helper for writing Excalidraw scenes in Python.

Every builder takes `step`: 0 = always visible, 1..n = appears at that step of the
animation. The step is stored in each element's `customData`, so it survives
editing the scene in excalidraw.com.
"""
import math, random

INK = "#1e1e1e"
C = {  # Excalidraw palette: (stroke, light fill)
    "blue": ("#1971c2", "#a5d8ff"), "green": ("#2f9e44", "#b2f2bb"), "violet": ("#6741d9", "#d0bfff"),
    "yellow": ("#f08c00", "#ffec99"), "red": ("#e03131", "#ffc9c9"), "gray": ("#495057", "#e9ecef"),
    "plain": (INK, "transparent"),
}
GRAY, RED, BLUE, GREEN, VIOLET, ORANGE = C["gray"][0], C["red"][0], C["blue"][0], C["green"][0], C["violet"][0], C["yellow"][0]
CHAR_W = 0.6     # Virgil glyph width ≈ 0.6 × font size (used for centring and the layout check)
WIDTH = 760      # canvas width every scene should fit in


class Scene:
    def __init__(self, seed=5020):
        self.els, self.labels, self.containers = [], {}, set()
        self.rnd = random.Random(seed)

    # ---- low level ----
    def _base(self, t, x, y, w, h, stroke=INK, bg="transparent", fill="solid", dashed=False, rounded=True, sw=2, step=0):
        e = {"id": f"e{len(self.els)}_{self.rnd.randrange(1 << 30)}", "type": t, "x": round(x, 1), "y": round(y, 1),
             "width": round(w, 1), "height": round(h, 1), "angle": 0, "strokeColor": stroke, "backgroundColor": bg,
             "fillStyle": fill, "strokeWidth": sw, "strokeStyle": "dashed" if dashed else "solid", "roughness": 1,
             "opacity": 100, "groupIds": [], "roundness": {"type": 3} if rounded else None,
             "seed": self.rnd.randrange(1, 2**31), "version": 1, "versionNonce": self.rnd.randrange(1, 2**31),
             "isDeleted": False, "boundElements": None, "updated": 1, "link": None, "locked": False,
             "customData": {"step": step}}
        self.els.append(e); return e

    # ---- shapes ----
    def text(self, cx, y, s, fs=20, color=INK, align="center", step=0):
        """Text centred on cx (or starting at cx when align='left'). Multi-line text becomes one element per line."""
        lines = s.split("\n")
        if len(lines) > 1:
            for i, l in enumerate(lines): self.text(cx, y + i * fs * 1.25, l, fs, color, align, step)
            return
        w, h = len(s) * fs * CHAR_W, fs * 1.25
        x = cx - w / 2 if align == "center" else cx
        e = self._base("text", x, y, w, h, stroke=color, rounded=False, step=step)
        e.update({"text": s, "originalText": s, "fontSize": fs, "fontFamily": 1, "textAlign": align,
                  "verticalAlign": "top", "baseline": int(fs * 0.9), "containerId": None, "lineHeight": 1.25})
        return e

    def box(self, x, y, w, h, label="", col="plain", fs=20, dashed=False, step=0, shape="rectangle", container=False):
        """A labelled shape. container=True marks a region that is meant to hold other things (skipped by the overlap check)."""
        s, b = C[col]
        e = self._base(shape, x, y, w, h, stroke=s, bg=b, dashed=dashed, step=step)
        if container: self.containers.add(e["id"])
        if label:
            n = label.count("\n") + 1
            before = len(self.els)
            self.text(x + w / 2, y + h / 2 - n * fs * 1.25 / 2, label, fs, step=step)
            for t in self.els[before:]: self.labels[t["id"]] = e["id"]
        return e

    def ellipse(self, x, y, w, h, label="", col="plain", fs=20, dashed=False, step=0, container=False):
        return self.box(x, y, w, h, label, col, fs, dashed, step, shape="ellipse", container=container)

    def circle(self, cx, cy, r, label="", col="plain", fs=18, step=0):
        return self.ellipse(cx - r, cy - r, 2 * r, 2 * r, label, col, fs, step=step)

    def dot(self, cx, cy, r=7, col="plain", step=0):
        s, _ = C[col]
        return self._base("ellipse", cx - r, cy - r, 2 * r, 2 * r, stroke=s, bg=s, step=step)

    def arrow(self, x1, y1, x2, y2, label="", dashed=False, both=False, fs=16, lx=0, ly=-24, color=INK, step=0, head="arrow"):
        """Arrow from (x1,y1) to (x2,y2). The label is centred at the midpoint, shifted by (lx, ly)."""
        e = self._base("arrow", x1, y1, abs(x2 - x1), abs(y2 - y1), stroke=color, dashed=dashed, rounded=False, step=step)
        e.update({"points": [[0, 0], [round(x2 - x1, 1), round(y2 - y1, 1)]], "lastCommittedPoint": None,
                  "startBinding": None, "endBinding": None, "startArrowhead": "arrow" if both else None,
                  "endArrowhead": head, "roundness": {"type": 2}})
        if label: self.text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label, fs, color, step=step)
        return e

    def line(self, x1, y1, x2, y2, dashed=False, color=INK, sw=2, step=0):
        e = self._base("line", x1, y1, abs(x2 - x1), abs(y2 - y1), stroke=color, dashed=dashed, rounded=False, sw=sw, step=step)
        e.update({"points": [[0, 0], [round(x2 - x1, 1), round(y2 - y1, 1)]], "lastCommittedPoint": None,
                  "startBinding": None, "endBinding": None, "startArrowhead": None, "endArrowhead": None})
        return e

    # ---- output ----
    def steps(self):
        return max((e["customData"]["step"] for e in self.els), default=0)

    def document(self):
        return {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": self.els,
                "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}

    def check(self, name):
        """Layout problems a reader would notice: overlapping labels, text outside the canvas, labels wider than their box."""
        problems, texts = [], [e for e in self.els if e["type"] == "text"]
        shapes = {e["id"]: e for e in self.els if e["type"] in ("rectangle", "ellipse")}
        for t in texts:
            if t["x"] < -4 or t["x"] + t["width"] > WIDTH + 4:
                problems.append(f"{name}: text '{t['text']}' runs outside the {WIDTH}px canvas (x {t['x']:.0f}–{t['x'] + t['width']:.0f})")
            owner = self.labels.get(t["id"])
            if owner and t["width"] > shapes[owner]["width"] - 6:
                problems.append(f"{name}: label '{t['text']}' ({t['width']:.0f}px) is wider than its box ({shapes[owner]['width']:.0f}px)")
        for i, a in enumerate(texts):
            for b in texts[i + 1:]:
                if _overlap(a, b, 2):
                    problems.append(f"{name}: texts overlap: '{a['text']}' and '{b['text']}'")
            for sid, s in shapes.items():
                if sid == self.labels.get(a["id"]): continue
                if s["width"] < 30 and s["height"] < 30: continue  # dots
                if _overlap(a, s, 4) and not _inside(a, s):
                    problems.append(f"{name}: text '{a['text']}' crosses the edge of a {s['type']} at ({s['x']:.0f},{s['y']:.0f})")
                elif _inside(a, s) and sid not in self.containers:
                    problems.append(f"{name}: text '{a['text']}' sits inside a {s['type']} it is not the label of (pass container=True if intended)")
        n = self.steps()
        used = {e["customData"]["step"] for e in self.els}
        for k in range(1, n + 1):
            if k not in used: problems.append(f"{name}: step {k} has no elements")
        return problems


def _overlap(a, b, pad):
    return not (a["x"] + a["width"] <= b["x"] + pad or b["x"] + b["width"] <= a["x"] + pad or
                a["y"] + a["height"] <= b["y"] + pad or b["y"] + b["height"] <= a["y"] + pad)


def _inside(a, b):
    return a["x"] >= b["x"] and a["y"] >= b["y"] and a["x"] + a["width"] <= b["x"] + b["width"] and a["y"] + a["height"] <= b["y"] + b["height"]


def on_circle(cx, cy, r, deg):
    """Point on a circle; 0° is the top, angles grow clockwise."""
    a = math.radians(deg)
    return cx + r * math.sin(a), cy - r * math.cos(a)
