"""Øvingseksamen 2 for IN5020 (laget for drillen, ikke en ekte eksamen).

Every calculation question is defined as data below; scenes() draws the figures from the same data,
and computed() recalculates each answer from it. See scripts/exams.py for the format.
"""
import itertools
from excal import Scene, GRAY, RED, BLUE, GREEN, INK

# ---------------------------------------------------------------------------
# Q6: byte order, 16-bit unsigned values sent from SPARC (big-endian) to Intel (little-endian)
BYTES_VALUES = {"port": 8080, "antall": 3}


def _be_bytes(v):
    return v.to_bytes(2, "big")


def _hex(b):
    return "[" + " ".join(f"{x:02X}" for x in b) + "]"


# ---------------------------------------------------------------------------
# Q11: vector clocks, consistent cut. Execution as a global sequence of events.
CUT_EVENTS = [  # (process, kind, message)
    ("P1", "local", None), ("P1", "send", "a"), ("P3", "local", None), ("P2", "recv", "a"),
    ("P2", "send", "b"), ("P3", "recv", "b"), ("P2", "local", None), ("P3", "local", None),
    ("P2", "send", "c"), ("P1", "local", None), ("P1", "recv", "c"), ("P1", "send", "d"),
    ("P3", "recv", "d"),
]
CUT_PROCS = ["P1", "P2", "P3"]
# candidate cuts: index of the last included event on each process (1-based within the process)
CUT_CANDIDATES = [(3, 4, 3), (4, 3, 2), (2, 2, 4)]


def _vector_history():
    idx = {p: i for i, p in enumerate(CUT_PROCS)}
    vc = {p: [0] * len(CUT_PROCS) for p in CUT_PROCS}
    hist = {p: [] for p in CUT_PROCS}
    sent = {}
    for p, kind, m in CUT_EVENTS:
        v = vc[p]
        if kind == "recv":
            v[:] = [max(a, b) for a, b in zip(v, sent[m])]
        v[idx[p]] += 1
        if kind == "send":
            sent[m] = list(v)
        hist[p].append(tuple(v))
    return hist


def _vstr(v):
    return "(" + ",".join(map(str, v)) + ")"


def _cut_option(cand):
    hist = _vector_history()
    return ", ".join(_vstr(hist[p][k - 1]) for p, k in zip(CUT_PROCS, cand))


def _consistent(cand):
    hist = _vector_history()
    last = [hist[p][k - 1] for p, k in zip(CUT_PROCS, cand)]
    n = len(CUT_PROCS)
    return all(last[i][j] <= last[j][j] for i in range(n) for j in range(n))


# ---------------------------------------------------------------------------
# Q12: Chandy–Lamport with two processes p, q and FIFO channels. x = time in the figure.
CL_Y = {"p": 110, "q": 270}
CL_INIT = {"p": 200, "q": 100}
CL_START = ("p", 230)  # p starts the snapshot at x = 230
CL_MSGS = [  # (src, send_x, dst, recv_x, amount or "marker")
    ("q", 120, "p", 330, 25),
    ("p", 180, "q", 280, 40),
    ("p", 230, "q", 470, "marker"),
    ("q", 380, "p", 560, 50),
    ("p", 420, "q", 600, 30),
    ("q", 470, "p", 650, "marker"),
]


def _cl_simulate():
    bal = dict(CL_INIT)
    rec_state, chan, recording = {}, {}, {}
    events = []
    for src, sx, dst, rx, a in CL_MSGS:
        events.append((sx, 0, "send", src, dst, a))
        events.append((rx, 1, "recv", src, dst, a))
    events.append((CL_START[1], -1, "start", CL_START[0], None, None))
    events.sort(key=lambda e: (e[0], e[1]))
    marker_sends = {(s, d): sx for s, sx, d, rx, a in CL_MSGS if a == "marker"}
    others = {"p": ["q"], "q": ["p"]}

    def record(proc, x):
        rec_state[proc] = bal[proc]
        for o in others[proc]:
            assert marker_sends[(proc, o)] == x, "marker must be sent when the process records"
            recording[(o, proc)] = True
            chan.setdefault((o, proc), [])

    for x, _, kind, s, d, a in events:
        if kind == "start":
            record(s, x)
        elif kind == "send" and a != "marker":
            bal[s] -= a
        elif kind == "recv" and a == "marker":
            if d not in rec_state:
                record(d, x)
                chan[(s, d)] = []
            recording[(s, d)] = False
        elif kind == "recv":
            bal[d] += a
            if recording.get((s, d)):
                chan[(s, d)].append(a)
    total = sum(rec_state.values()) + sum(sum(v) for v in chan.values())
    assert total == sum(CL_INIT.values()), "snapshot must conserve the money"
    return rec_state, chan


def _cl_fmt(p, q, qp, pq):
    f = lambda c: "{ " + ", ".join(f"${a}" for a in c) + " }" if c else "{ }"
    return f"p = ${p}, q = ${q}, kanal q→p = {f(qp)}, kanal p→q = {f(pq)}"


# ---------------------------------------------------------------------------
# Q14: Ricart–Agrawala after application messages with Lamport clocks.
RA_Y = {"p1": 60, "p2": 150, "p3": 240, "p4": 330}
RA_MSGS = [  # (name, src, send_x, dst, recv_x)
    ("m1", "p4", 130, "p3", 220),
    ("m2", "p3", 300, "p1", 400),
    ("m3", "p2", 160, "p4", 360),
    ("m4", "p1", 480, "p2", 580),
    ("m5", "p3", 520, "p4", 640),
]
RA_ID = {"p1": 1, "p2": 2, "p3": 3, "p4": 4}


def _ra_clocks():
    c = {p: 0 for p in RA_Y}
    ev = []
    for n, s, sx, d, rx in RA_MSGS:
        ev.append((sx, "send", s, n)); ev.append((rx, "recv", d, n))
    ev.sort()
    stamp = {}
    for x, kind, p, n in ev:
        if kind == "send":
            c[p] += 1; stamp[n] = c[p]
        else:
            c[p] = max(c[p], stamp[n]) + 1
    return c


def _ra_order():
    c = _ra_clocks()
    req = {p: (c[p] + 1, RA_ID[p]) for p in c}  # the request is a send event: increment, then attach
    # simulate Ricart–Agrawala: everyone is WANTED; a process replies at once unless its own request is smaller
    deferred = {p: [] for p in req}
    replies = {p: set() for p in req}
    for p in req:
        for q in req:
            if p == q: continue
            if req[q] < req[p]: deferred[q].append(p)    # q defers its reply to p
            else: replies[p].add(q)
    order, done = [], set()
    while len(order) < len(req):
        ready = [p for p in req if p not in done and len(replies[p]) == len(req) - 1]
        assert len(ready) == 1, "exactly one process may enter at a time"
        p = ready[0]; order.append(p); done.add(p)
        for q in deferred[p]: replies[q].add(p)          # on exit, send the deferred replies
    return order


def _ra_text(order):
    return f"{order[0]} først, deretter {order[1]}, {order[2]}, og {order[3]} sist"


# ---------------------------------------------------------------------------
# Q15: bully election
BULLY_N, BULLY_K = 8, 3


def _bully_counts():
    alive = set(range(1, BULLY_N))      # P_N (the coordinator) has crashed
    started, queue = set(), [BULLY_K]
    election = answer = 0
    while queue:
        p = queue.pop(0)
        if p in started: continue
        started.add(p)
        for q in range(p + 1, BULLY_N + 1):
            election += 1                # election messages to the crashed coordinator are counted too
            if q in alive:
                answer += 1
                queue.append(q)
    coordinator = len(alive) - 1        # highest live process informs all lower ids
    return election, answer, coordinator


# ---------------------------------------------------------------------------
# Q17: message ordering. Each message is multicast to the two other processes.
ORD_Y = {"P1": 70, "P2": 190, "P3": 310}
ORD_MSGS = {  # name: (sender, send_x, {receiver: recv_x})
    "m1": ("P1", 140, {"P2": 250, "P3": 600}),
    "m2": ("P2", 300, {"P1": 420, "P3": 450}),
    "m3": ("P1", 520, {"P2": 560, "P3": 700}),
}
ORD_NAMES = ["upålitelig FIFO", "pålitelig FIFO", "upålitelig causal", "pålitelig causal"]
ORD_STRONGER = {  # guarantee -> guarantees it implies
    "pålitelig causal": {"upålitelig causal", "pålitelig FIFO", "upålitelig FIFO"},
    "upålitelig causal": {"upålitelig FIFO"}, "pålitelig FIFO": {"upålitelig FIFO"}, "upålitelig FIFO": set(),
}


def _ord_satisfied():
    procs = list(ORD_Y)
    # vector clocks over send/receive events in time order
    ev = []
    for m, (s, sx, rcv) in ORD_MSGS.items():
        ev.append((sx, "send", s, m))
        for r, rx in rcv.items(): ev.append((rx, "recv", r, m))
    ev.sort()
    vc = {p: [0] * len(procs) for p in procs}
    send_vc, send_x, delivered = {}, {}, {p: [] for p in procs}
    for x, kind, p, m in ev:
        i = procs.index(p)
        if kind == "recv":
            vc[p] = [max(a, b) for a, b in zip(vc[p], send_vc[m])]
            delivered[p].append(m)       # every process delivers in arrival order
        vc[p][i] += 1
        if kind == "send": send_vc[m] = list(vc[p]); send_x[m] = x
    hb = lambda a, b: all(u <= v for u, v in zip(send_vc[a], send_vc[b])) and send_vc[a] != send_vc[b]
    fifo = lambda a, b: ORD_MSGS[a][0] == ORD_MSGS[b][0] and send_x[a] < send_x[b]

    def check(rel, reliable):
        for p in procs:
            seq = delivered[p]
            for a in ORD_MSGS:
                for b in ORD_MSGS:
                    if a == b or not rel(a, b): continue
                    if reliable:
                        if b in seq and p in ORD_MSGS[a][2] and (a not in seq or seq.index(a) > seq.index(b)): return False
                    elif a in seq and b in seq and seq.index(a) > seq.index(b): return False
        return True
    return {"upålitelig FIFO": check(fifo, False), "pålitelig FIFO": check(fifo, True),
            "upålitelig causal": check(hb, False), "pålitelig causal": check(hb, True)}


def _ord_strongest():
    sat = {g for g, ok in _ord_satisfied().items() if ok}
    top = [g for g in sat if not any(g in ORD_STRONGER[h] for h in sat)]
    assert len(top) == 1, f"strongest guarantee must be unique, got {top}"
    return top[0]


# ---------------------------------------------------------------------------
# Q18: sequential consistency on registers x, y (initially 0)
SC_PROGS = {
    "P1": [("w", "x", 1), ("w", "x", 3)],
    "P2": [("w", "y", 2), ("r", "x", 3)],
    "P3": [("r", "y", 2), ("r", "x", 1)],
    "P4": [("r", "x", 3), ("r", "y", 0)],
}
SC_WITNESS = [("P1", 0), ("P2", 0), ("P3", 0), ("P3", 1), ("P1", 1), ("P2", 1), ("P4", 0), ("P4", 1)]


def _sc_legal(seq):
    mem = {"x": 0, "y": 0}
    for p, i in seq:
        op, reg, val = SC_PROGS[p][i]
        if op == "w": mem[reg] = val
        elif mem[reg] != val: return False
    return True


def _sc_interleavings():
    procs = list(SC_PROGS)
    slots = [p for p in procs for _ in SC_PROGS[p]]
    for perm in set(itertools.permutations(slots)):
        nxt = {p: 0 for p in procs}
        seq = []
        for p in perm:
            seq.append((p, nxt[p])); nxt[p] += 1
        yield seq


def _sc_answer():
    exists = any(_sc_legal(s) for s in _sc_interleavings())
    witness_ok = _sc_legal(SC_WITNESS)
    if exists: return 0 if witness_ok else 3
    return 1


def _sc_code():
    def fmt(op):
        o, r, v = op
        return f"write({r}, {v})" if o == "w" else f"read({r}) → {v}"
    lines = []
    for p, ops in SC_PROGS.items():
        lines.append(f"{p}:  " + ";   ".join(fmt(o) for o in ops))
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Q24: Pastry, simplified 16-bit GUIDs (4 hex digits)
PASTRY_A = 0x7C21
PASTRY_LEAF = [0x7BC4, 0x7BE0, 0x7C12, 0x7C3E, 0x7C4F, 0x7C66]
PASTRY_KEY = 0x7C40


def _pastry_target():
    assert min(PASTRY_LEAF) <= PASTRY_KEY <= max(PASTRY_LEAF), "key must lie inside the leaf set range"
    cands = PASTRY_LEAF + [PASTRY_A]
    d = sorted((abs(c - PASTRY_KEY), c) for c in cands)
    assert d[0][0] != d[1][0], "no ties"
    return d[0][1]


# ---------------------------------------------------------------------------
# Q25: Paxos. Timestamps {N, id} compared by N first, then id.
PAXOS_PREPARE = (3, 4)
PAXOS_OWN = "gul"
PAXOS_PROMISES = [  # (acceptor, accepted timestamp or None, accepted value)
    ("A1", (1, 3), "rød"),
    ("A2", (2, 2), "grønn"),
    ("A3", None, None),
    ("A4", (2, 1), "blå"),
]


def _paxos_value():
    acc = [(t, v) for _, t, v in PAXOS_PROMISES if t]
    assert all(t < PAXOS_PREPARE for t, _ in acc)
    if not acc: return PAXOS_OWN
    return max(acc)[1]


def _ts(t):
    return "{" + f"{t[0]},{t[1]}" + "}"


# ---------------------------------------------------------------------------
# Q27: jitter compensation. Packet i sent at PERIOD*(i-1); arrival times below.
JIT_PERIOD = 40
JIT_ARRIVAL = [95, 150, 170, 260, 245, 290, 330]


def _jitter_buffer():
    a1 = JIT_ARRIVAL[0]
    need = [a - a1 - JIT_PERIOD * i for i, a in enumerate(JIT_ARRIVAL)]
    delays = [a - JIT_PERIOD * i for i, a in enumerate(JIT_ARRIVAL)]
    assert sorted(delays)[-1] != sorted(delays)[-2], "unique maximum delay"
    return max(0, max(need))


# ---------------------------------------------------------------------------
# Option lists for the calculation questions (built from the data)
def _opts_bytes():
    p, a = BYTES_VALUES["port"], BYTES_VALUES["antall"]
    sp = int.from_bytes(_be_bytes(p), "little"); sa = int.from_bytes(_be_bytes(a), "little")
    return [f"port = {p} og antall = {a}", f"port = {sp} og antall = {sa}",
            f"port = {sp} og antall = {a}", f"port = {p} og antall = {sa}"]


def _opts_cut():
    return [_cut_option(CUT_CANDIDATES[0]), _cut_option(CUT_CANDIDATES[1]), _cut_option(CUT_CANDIDATES[2]),
            "Ingen av kombinasjonene"]


def _opts_cl():
    return [_cl_fmt(185, 65, [50], []), _cl_fmt(160, 115, [25], []), _cl_fmt(160, 65, [50], []),
            _cl_fmt(160, 65, [25, 50], [])]


OPTS_RA = [_ra_text(["p3", "p4", "p1", "p2"]), _ra_text(["p3", "p1", "p4", "p2"]),
           _ra_text(["p1", "p2", "p3", "p4"]), _ra_text(["p2", "p1", "p4", "p3"])]
OPTS_BULLY = ["5", "10", "15", "31"]
OPTS_ORD = ["Upålitelig FIFO-levering", "Pålitelig causal-levering", "Upålitelig causal-levering",
            "Pålitelig FIFO-levering"]
OPTS_SC = [
    "Ja: w(x,1), w(y,2), P3 leser y = 2, P3 leser x = 1, w(x,3), P2 leser x = 3, P4 leser x = 3, P4 leser y = 0 er en gyldig sammenfletting",
    "Nei: P4 krever at write(x, 3) skjer før write(y, 2), mens P3 krever at write(y, 2) skjer før write(x, 3)",
    "Nei: P2 leser x = 3 selv om P1 også har skrevet x = 1, så P2 har gått glipp av en skriving",
    "Ja: hver lesing returnerer en verdi som faktisk er skrevet (eller startverdien 0), og det er nok",
]
OPTS_PASTRY = ["7C4F", "7C21 (A leverer meldingen selv)", "7C3E", "7C66"]
OPTS_PAXOS = ["rød", "blå", "gul", "grønn"]
OPTS_JIT = ["55 ms", "45 ms", "140 ms", "15 ms"]


def _only(opts, text):
    assert opts.count(text) == 1, (text, opts)
    return opts.index(text)


def computed():
    bp, ba = BYTES_VALUES["port"], BYTES_VALUES["antall"]
    sp = int.from_bytes(_be_bytes(bp), "little"); sa = int.from_bytes(_be_bytes(ba), "little")
    cons = [i for i, c in enumerate(CUT_CANDIDATES) if _consistent(c)]
    assert len(cons) <= 1, "at most one candidate cut may be consistent"
    rec, chan = _cl_simulate()
    el, _, _ = _bully_counts()
    hex_opts = {"7C4F": 0x7C4F, "7C21 (A leverer meldingen selv)": 0x7C21, "7C3E": 0x7C3E, "7C66": 0x7C66}
    strongest = _ord_strongest()
    return {
        6: _only(_opts_bytes(), f"port = {sp} og antall = {sa}"),
        11: cons[0] if cons else 3,
        12: _only(_opts_cl(), _cl_fmt(rec["p"], rec["q"], chan[("q", "p")], chan[("p", "q")])),
        14: _only(OPTS_RA, _ra_text(_ra_order())),
        15: _only(OPTS_BULLY, str(el)),
        17: _only([o.lower() for o in OPTS_ORD], (strongest + "-levering").lower()),
        18: _sc_answer(),
        24: _only(OPTS_PASTRY, [k for k, v in hex_opts.items() if v == _pastry_target()][0]),
        25: _only(OPTS_PAXOS, _paxos_value()),
        27: _only(OPTS_JIT, f"{_jitter_buffer()} ms"),
    }


# ---------------------------------------------------------------------------
# Figures
def _lines(s, ys, x0=80, x1=730):
    for p, y in ys.items():
        s.text(40, y - 12, p, 18)
        s.arrow(x0, y, x1, y, color=GRAY)


def scenes():
    out = {}

    # Q12: Chandy–Lamport
    s = Scene()
    _lines(s, CL_Y)
    labels = {  # (src, send_x): (label x, label y)
        ("q", 120): (140, 222), ("p", 180): (225, 130), ("p", 230): (285, 180),
        ("q", 380): (557, 150), ("p", 420): (600, 214), ("q", 470): (665, 150),
    }
    for src, sx, dst, rx, a in CL_MSGS:
        y1, y2 = CL_Y[src], CL_Y[dst]
        marker = a == "marker"
        s.dot(sx, y1, col="green" if (src, sx) == CL_START else "plain"); s.dot(rx, y2)
        s.arrow(sx, y1, rx, y2, color=RED if marker else BLUE, dashed=marker)
        lx, ly = labels[(src, sx)]
        s.text(lx, ly, "marker" if marker else f"${a}", 16, RED if marker else BLUE)
    s.text(CL_START[1], CL_Y["p"] - 44, "p starter snapshot", 16, GREEN)
    out["P2-q12"] = s

    # Q14: Ricart–Agrawala
    s = Scene()
    _lines(s, RA_Y)
    ra_lab = {"m1": (150, 262), "m2": (330, 112), "m3": (240, 172), "m4": (560, 92), "m5": (600, 262)}
    for n, src, sx, dst, rx in RA_MSGS:
        y1, y2 = RA_Y[src], RA_Y[dst]
        s.dot(sx, y1); s.dot(rx, y2)
        s.arrow(sx, y1, rx, y2, color=BLUE)
        s.text(*ra_lab[n], n, 16, BLUE)
    out["P2-q14"] = s

    # Q17: message ordering
    s = Scene()
    _lines(s, ORD_Y)
    ord_lab = {("m1", "P2"): (165, 128), ("m1", "P3"): (545, 262), ("m2", "P1"): (330, 98),
               ("m2", "P3"): (355, 262), ("m3", "P2"): (512, 128), ("m3", "P3"): (680, 228)}
    for m, (snd, sx, rcv) in ORD_MSGS.items():
        s.dot(sx, ORD_Y[snd])
        for r, rx in rcv.items():
            s.dot(rx, ORD_Y[r])
            s.arrow(sx, ORD_Y[snd], rx, ORD_Y[r], color=BLUE)
            s.text(*ord_lab[(m, r)], m, 16, BLUE)
    out["P2-q17"] = s
    return out


# ---------------------------------------------------------------------------
_hist = _vector_history()
_CUT_TABLE = [["P1", "P2", "P3"]] + [
    [_vstr(_hist[p][i]) if i < len(_hist[p]) else "" for p in CUT_PROCS]
    for i in range(max(len(v) for v in _hist.values()))
]

EXAM = {
    "id": "practice-2",
    "title": "Øvingseksamen 2",
    "kind": "Øvingseksamen laget for drillen (ikke en ekte eksamen)",
    "minutes": 240,
    "questions": [
        # 1 ---------------------------------------------------------------- L01
        {
            "points": 3, "topic": "intro", "calc": False,
            "blocks": [{"t": "b", "text": "Et konsortium av banker publiserer grensesnittene til betalingstjenesten sin som en åpen standard som beskriver både syntaks og semantikk for hver operasjon. Dermed kan leverandører som aldri har snakket med hverandre, lage klienter og nye tjenester som virker sammen med systemet. Hvilket mål for distribuerte systemer er dette først og fremst et eksempel på?"}],
            "options": ["Skalerbarhet (scalability)", "Distribusjonstransparens (distribution transparency)",
                        "Åpenhet (openness)", "Feiltoleranse (fault tolerance)"],
            "answer": 2,
            "why": "Et åpent distribuert system tilbyr tjenester etter standardiserte regler som beskriver syntaks og semantikk, slik at komponenter fra ulike leverandører kan kobles sammen og systemet kan utvides. Skalerbarhet handler om vekst i størrelse, geografi eller administrasjon, ikke om publiserte grensesnitt. Transparens skjuler at systemet er distribuert, og feiltoleranse handler om å tåle feil; ingen av dem er poenget med en publisert standard.",
        },
        # 2 ---------------------------------------------------------------- L01 (sample style)
        {
            "points": 3, "topic": "intro", "calc": False,
            "blocks": [{"t": "b", "text": "En gruppe utviklet en tjeneste der alle noder kjørte samme operativsystem, samme språkversjon og samme interne dataformat, og nodene sendte derfor rå minnestrukturer til hverandre. Da organisasjonen la til noen ARM-baserte maskiner med et annet operativsystem, begynte nodene å tolke hverandres data feil. Hvilken av de falske antakelsene som nybegynnere i distribuerte systemer ofte gjør, bygde utviklerne på?"}],
            "options": ["Nettverket er homogent", "Båndbredden er uendelig", "Nettverket er pålitelig",
                        "Transportkostnaden er null"],
            "answer": 0,
            "why": "Utviklerne antok at alle maskiner og plattformer i nettverket er like (homogene), og sendte derfor rå minnestrukturer uten en felles ekstern datarepresentasjon. Problemet oppsto ikke på grunn av tapte meldinger (pålitelighet), for lite båndbredde eller kostnaden ved å sende data, men fordi nye plattformer representerer data annerledes.",
        },
        # 3 ---------------------------------------------------------------- L02
        {
            "points": 3, "topic": "system-models", "calc": False,
            "blocks": [{"t": "b", "text": "Tjeneste A lar brukeren laste ned et bilderedigeringsprogram kompilert til WebAssembly, som så kjører i nettleseren og gjør nesten alt arbeidet lokalt. Tjeneste B gir brukeren et vindu mot et fjernt skrivebord (som VNC), der all applikasjonslogikk kjører på serveren og klienten bare viser skjermbilder og sender tastetrykk. Hvordan klassifiseres de to klient–tjener-variantene?"}],
            "options": ["A er en tynn klient (thin client), B er mobil kode",
                        "A er mobil kode, B er en tynn klient (thin client)",
                        "Begge er mobile agenter, fordi programkode flyttes over nettverket",
                        "A er en mobil agent fordi den bærer med seg tilstand, B er mobil kode"],
            "answer": 1,
            "why": "Mobil kode betyr at kode lastes ned fra serveren og kjøres lokalt hos klienten, slik som WebAssembly eller Java-appleter (A). En tynn klient flytter kompleksiteten til serversiden, og klienten er bare et vindu mot den (B, som VNC eller remote gaming). Ingen av dem er mobile agenter: en mobil agent er et kjørende program med egen tilstand som selv flytter seg mellom verter.",
        },
        # 4 ---------------------------------------------------------------- L02
        {
            "points": 3, "topic": "system-models", "calc": False,
            "blocks": [{"t": "b", "text": "Tre systemer bruker hver sin cache: (1) en reiseapp laster ned rutetabellen slik at den virker uten nettforbindelse, (2) en nettbutikk holder resultatene av hyppige databasespørringer i minnet på applikasjonsserveren, og (3) et nyhetsnettsted lar en tjeneste som Cloudflare levere bildene fra en node nær brukeren. Hvilken klassifisering av de tre cachene stemmer med forelesningen?"}],
            "options": ["(1) proxy-cache, (2) klientcache, (3) servercache",
                        "(1) servercache, (2) CDN, (3) klientcache",
                        "(1) CDN, (2) servercache, (3) proxy-cache",
                        "(1) klientcache, (2) servercache, (3) CDN"],
            "answer": 3,
            "why": "Forelesningen deler cacher i tre typer: klientcache (nettleseren eller en app som har lastet ned dataene den trenger for å fungere uten tilkobling), servercache (typisk gjentatte databasekall) og CDN (innhold caches nær brukerens fysiske plassering, f.eks. Cloudflare). De andre alternativene bytter om på rollene; appen i (1) er ingen delt proxy, og applikasjonsserveren i (2) er ikke et CDN.",
        },
        # 5 ---------------------------------------------------------------- L03
        {
            "points": 3, "topic": "object-based", "calc": False,
            "blocks": [{"t": "b", "text": "Et objekt med feltene navn (streng), alder (heltall) og by (streng) skal sendes over nettverket. Hvilken påstand om tre vanlige marshalling-formater (eksterne datarepresentasjoner) er riktig?"}],
            "options": ["Java-serialisering sender bare feltverdiene, fordi mottakeren alltid har den samme klassefilen og derfor ikke trenger noen typeinformasjon",
                        "XML er et binært format som er mer kompakt enn CORBA CDR, men det krever at begge sider har kompilert det samme IDL-grensesnittet",
                        "CDR sender bare verdiene i fast rekkefølge, siden begge sider kjenner typene fra IDL; Java-serialisering tar med klasseinformasjon",
                        "Alle tre formatene krever at avsender og mottaker bruker samme byte-rekkefølge, ellers kan mottakeren ikke tolke heltallene"],
            "answer": 2,
            "why": "I CORBA CDR kjenner begge sider typene fra IDL-definisjonen, så meldingen inneholder bare verdiene i fast rekkefølge (byte-rekkefølgen angis av avsenderen og konverteres ved behov). Java-serialisering skriver også klassenavn og versjonsnummer slik at mottakeren kan rekonstruere objektet, så den sender ikke bare verdier. XML er tekstbasert og selvbeskrivende, og derfor større, ikke mer kompakt. CDR og XML krever ikke lik byte-rekkefølge hos avsender og mottaker.",
        },
        # 6 ---------------------------------------------------------------- L03 (calc, sample style)
        {
            "points": 4, "topic": "object-based", "calc": True,
            "blocks": [
                {"t": "b", "text": "En server på en SPARC-maskin (big-endian) returnerer to 16-bits heltall uten fortegn (unsigned short) til en klient på en Intel-maskin (little-endian). Verdiene ligger slik i serverens minne og kopieres byte for byte inn i svarmeldingen, uten noen konvertering til en felles ekstern datarepresentasjon. Hvilke desimalverdier leser Intel-klienten når den tolker de to bytene for hver verdi direkte i sitt eget format?"},
                {"t": "code", "text": f"port   = {BYTES_VALUES['port']}   →  {_hex(_be_bytes(BYTES_VALUES['port']))}\nantall = {BYTES_VALUES['antall']}      →  {_hex(_be_bytes(BYTES_VALUES['antall']))}"},
            ],
            "options": _opts_bytes(),
            "answer": 1,
            "why": "Intel leser den første byten som den minst signifikante. [1F 90] blir derfor 0x901F = 9·4096 + 0·256 + 1·16 + 15 = 36 895, og [00 03] blir 0x0300 = 3·256 = 768. Begge verdiene endres, fordi ingen av dem har like byter i begge posisjoner, så alternativene der én eller begge verdiene er uendret, er feil. Derfor må RPC/RMI bruke en felles ekstern datarepresentasjon eller la mottakeren konvertere.",
        },
        # 7 ---------------------------------------------------------------- L03
        {
            "points": 3, "topic": "object-based", "calc": False,
            "blocks": [{"t": "b", "text": "En objektserver bruker en aktiveringspolicy (activation policy) der et transient objekt opprettes først når det kommer et kall til det, og fjernes igjen når ingen klienter lenger er bundet til det. Hva er den viktigste ulempen med denne policyen?"}],
            "options": ["Det første kallet tar lengre tid, fordi objektet må opprettes før kallet kan utføres",
                        "Objektet opptar serverens ressurser også i perioder der ingen klienter bruker det",
                        "Klienten må selv starte serverprosessen før den kan gjøre det første kallet",
                        "Objektadapteren kan ikke lenger velge en trådpolicy for objektet"],
            "answer": 0,
            "why": "Fordelen med å opprette objektet ved første kall er at det bare bruker serverens ressurser når det trengs; ulempen er at kallet blir tregere fordi objektet først må lages. Å bruke ressurser når ingen klienter er tilkoblet er ulempen ved den alternative policyen, der alle transiente objekter opprettes ved oppstart. Aktivering skjer på serversiden (klienten starter ikke prosessen), og trådpolicyen er et eget, uavhengig valg i objektadapteren.",
        },
        # 8 ---------------------------------------------------------------- L04
        {
            "points": 3, "topic": "components-web", "calc": False,
            "blocks": [{"t": "b", "text": "I komponentmodellen fra forelesningen beskrives en komponent som C = (P, PM, RM, E). Hva er de påkrevde metodene (required methods, RM), som til sammen utgjør komponentens påkrevde grensesnitt?"}],
            "options": ["Metodene komponenten tilbyr, og som andre komponenter kan kalle",
                        "Metodene komponentplattformen krever at alle komponenter implementerer for å kunne deployeres",
                        "Datastrømmene komponenten mottar, uavhengig av hvem som kaller hvem",
                        "Metodekallene komponenten selv kan komme til å gjøre, og som må tilbys av andre komponenter"],
            "answer": 3,
            "why": "Et påkrevd grensesnitt er settet av metodekall komponenten potensielt gjør, og det må bindes til tilbudte grensesnitt hos andre komponenter på plattformen. Bindingen følger retningen på metodekallene, ikke retningen på dataflyten. Metodene komponenten selv tilbyr, er de tilbudte metodene (PM). Det plattformen krever, hører til kontrakten mellom komponent og plattform, ikke til RM.",
        },
        # 9 ---------------------------------------------------------------- L04
        {
            "points": 3, "topic": "components-web", "calc": False,
            "blocks": [
                {"t": "b", "text": "To versjoner av samme forretningsmetode er vist under. Hvilken påstand er riktig?"},
                {"t": "code", "text": "// Versjon A\nvoid transfer(Account a, Account b, int sum) {\n    Transaction tx = txService.begin();\n    security.check(caller, \"transfer\");\n    a.withdraw(sum); b.deposit(sum);\n    tx.commit();\n}\n\n// Versjon B (kjører i en EJB-container)\n@TransactionAttribute(REQUIRED)\n@RolesAllowed(\"teller\")\nvoid transfer(Account a, Account b, int sum) {\n    a.withdraw(sum); b.deposit(sum);\n}"},
            ],
            "options": ["A er implisitt middleware, fordi transaksjons- og sikkerhetstjenestene er en del av mellomvaren",
                        "B er implisitt: containeren fanger opp kallet og håndterer transaksjon og sikkerhet slik det er deklarert",
                        "B krever at klienten starter transaksjonen før kallet, ellers kjøres metoden uten transaksjon",
                        "Begge er eksplisitt middleware, siden transaksjons- og sikkerhetstjenestene uansett utføres av mellomvaren under kjøring"],
            "answer": 1,
            "why": "I implisitt middleware angir utvikleren bare deklarativt (annotasjoner eller deployment descriptor) hvilke tjenester metoden trenger, og containeren fanger opp kallet og starter og avslutter transaksjonen og sjekker tilgang. I A er applikasjonslogikken sammenvevd med eksplisitte kall til mellomvaretjenester, og det er nettopp eksplisitt middleware. Med REQUIRED starter containeren selv en transaksjon hvis klienten ikke har en, og at tjenestene kjøres av mellomvaren gjør ikke B eksplisitt.",
        },
        # 10 --------------------------------------------------------------- L04
        {
            "points": 3, "topic": "components-web", "calc": False,
            "blocks": [{"t": "b", "text": "En utvikler skal bruke en ekstern valutatjeneste. Hun finner tjenesten ved å søke i et register, henter tjenestebeskrivelsen derfra, genererer en stub og sender deretter forespørsler som SOAP-meldinger over HTTP. Hvilken rolle spiller UDDI i dette forløpet?"}],
            "options": ["UDDI beskriver operasjonene, meldingsformatene og bindingen til protokoll for tjenesten",
                        "UDDI pakker forespørselen i en konvolutt med hode og kropp før den sendes",
                        "UDDI er katalogtjenesten der tilbydere publiserer tjenester og klienter slår dem opp",
                        "UDDI genererer stuben automatisk ut fra Java-grensesnittet til tjenesten"],
            "answer": 2,
            "why": "UDDI er katalogtjenesten (directory/discovery service) i web services-arkitekturen: tilbydere publiserer tjenestene sine der, og klienter slår dem opp og finner tjenestebeskrivelsen. Selve beskrivelsen av operasjoner, meldinger og binding er WSDL, og konvolutten med header og body er SOAP. Stuben genereres av verktøy ut fra WSDL-beskrivelsen, ikke av UDDI.",
        },
        # 11 --------------------------------------------------------------- L05 (calc, sample style)
        {
            "points": 4, "topic": "time-coordination", "calc": True,
            "blocks": [
                {"t": "b", "text": "I en distribuert utførelse med tre prosesser vedlikeholder hver prosess en vektorklokke. Tabellen viser verdien til vektorklokken etter hver hendelse, i rekkefølge ovenfra og ned for hver prosess (i stedet for selve hendelsene). Hvilken kombinasjon av vektorklokker, én for den siste hendelsen som tas med fra hver av P1, P2 og P3, beskriver et konsistent snitt (consistent cut)?"},
                {"t": "table", "rows": _CUT_TABLE},
            ],
            "options": _opts_cut(),
            "answer": 0,
            "why": "Et snitt med siste hendelser V1, V2, V3 er konsistent hvis Vi[j] ≤ Vj[j] for alle i og j, altså at ingen prosess har sett flere hendelser fra Pj enn snittet tar med fra Pj. (3,0,0), (2,4,0), (2,2,3) oppfyller dette: P2 og P3 har sett 2 hendelser fra P1 (≤ 3), og P3 har sett 2 fra P2 (≤ 4). I (4,4,0), (2,3,0), (2,2,2) har P1 sett 4 hendelser fra P2, men snittet tar bare med 3. I (2,0,0), (2,2,0), (5,4,4) har P3 sett 5 fra P1 og 4 fra P2, men snittet har bare 2 av hver.",
        },
        # 12 --------------------------------------------------------------- L05 (calc)
        {
            "points": 4, "topic": "time-coordination", "calc": True,
            "blocks": [
                {"t": "b", "text": f"To prosesser p og q overfører penger til hverandre over FIFO-kanaler i begge retninger. Før det som er vist, har p ${CL_INIT['p']} og q ${CL_INIT['q']}. En sending trekker beløpet fra avsenderen med en gang, og mottakeren legger det til når det ankommer. Prosess p starter Chandy–Lamport-snapshot-algoritmen ved det merkede punktet. Markører er stiplet. Hvilken global tilstand blir registrert?"},
                {"t": "svg", "scene": "P2-q12"},
            ],
            "options": _opts_cl(),
            "answer": 3,
            "why": "p registrerer $160 (200 − 40) og tar deretter opp kanalen q→p. q sender $25, mottar $40 og sender $50 før markøren kommer, så q registrerer 100 − 25 + 40 − 50 = $65 og setter p→q = { } (de $30 kommer etter markøren). p mottar både $25 og $50 etter sin egen registrering og før markøren fra q, så q→p = { $25, $50 }, og summen 160 + 65 + 75 = 300 stemmer med startsummen. De andre alternativene glemmer $25 eller registrerer en saldo fra feil tidspunkt.",
        },
        # 13 --------------------------------------------------------------- L05
        {
            "points": 3, "topic": "time-coordination", "calc": False,
            "blocks": [{"t": "b", "text": "En gruppe prosesser skal bli enige om å utføre (commit) eller avbryte (abort) en operasjon. En foreslått protokoll lar hver prosess straks bestemme «abort», uansett hva prosessene foreslo og uten å sende noen meldinger. Hvilken egenskap ved konsensus bryter protokollen?"}],
            "options": ["Enighet (agreement)", "Terminering (termination)",
                        "Integritet/validitet (non-triviality)", "Ingen, protokollen løser konsensus"],
            "answer": 2,
            "why": "Alle korrekte prosesser bestemmer samme verdi, så enighet holder, og alle bestemmer seg i endelig tid, så terminering holder. Men integritet/validitet (non-triviality) krever at den bestemte verdien henger sammen med forslagene, f.eks. at hvis alle foreslår commit, så blir commit bestemt. En protokoll som alltid gir samme svar, er triviell og løser derfor ikke konsensus.",
        },
        # 14 --------------------------------------------------------------- L05 (calc)
        {
            "points": 4, "topic": "time-coordination", "calc": True,
            "blocks": [
                {"t": "b", "text": "Fire prosesser p1, p2, p3 og p4 med identifikatorer 1, 2, 3 og 4 bruker Ricart–Agrawala for gjensidig utelukkelse (mutual exclusion), med Lamport-klokker som tidsstempler. Alle klokker starter på 0. Ved sending økes klokken med 1, og verdien legges ved meldingen. Ved mottak settes klokken til max(lokal, mottatt) + 1. Etter at applikasjonsmeldingene i figuren er levert, ber alle fire prosessene om tilgang til den kritiske seksjonen samtidig. Forespørselen er en sendehendelse, så den får tidsstempelet <T, id>. Ved likt T vinner lavest id. I hvilken rekkefølge går prosessene inn i den kritiske seksjonen?"},
                {"t": "svg", "scene": "P2-q14"},
            ],
            "options": OPTS_RA,
            "answer": 1,
            "why": "Klokkene etter applikasjonsmeldingene: p4 sender m1 (1), p2 sender m3 (1), p3 mottar m1 (2) og sender m2 (3), p4 mottar m3 (2), p1 mottar m2 (4) og sender m4 (5), p3 sender m5 (4), p2 mottar m4 (6), p4 mottar m5 (5). Forespørslene får da <6,1>, <7,2>, <5,3> og <6,4>. Ricart–Agrawala slipper inn prosessene i stigende tidsstempelrekkefølge: p3 (5), så p1 og p4 med T = 6, der p1 vinner på lavere id, og til slutt p2 (7). Å ordne etter id eller la høyest id vinne ved likhet gir de andre alternativene.",
        },
        # 15 --------------------------------------------------------------- L05 (calc)
        {
            "points": 4, "topic": "time-coordination", "calc": True,
            "blocks": [{"t": "b", "text": f"Et system har {BULLY_N} prosesser P1, …, P{BULLY_N}, og P{BULLY_N} er koordinator. P{BULLY_N} krasjer, og P{BULLY_K} er den eneste som oppdager det. Prosessene bruker bully-algoritmen: en prosess som starter et valg, sender en election-melding til alle prosesser med høyere id, og en prosess som mottar en election-melding, svarer og starter sitt eget valg (med mindre den allerede har startet ett). Anta at ingen andre prosesser feiler, at hver prosess starter høyst ett valg, og at election-meldinger til den krasjede P{BULLY_N} også telles. Hvor mange election-meldinger sendes totalt (answer- og coordinator-meldinger telles ikke)?"}],
            "options": OPTS_BULLY,
            "answer": 2,
            "why": "P3 sender til P4–P8 (5 meldinger). P4, P5, P6 og P7 mottar alle election-meldinger og starter hvert sitt valg: P4 sender 4, P5 sender 3, P6 sender 2 og P7 sender 1. Totalt 5 + 4 + 3 + 2 + 1 = 15. 5 teller bare P3 sine meldinger, 10 utelater meldingene til den krasjede P8, og 31 tar også med 10 answer- og 6 coordinator-meldinger.",
        },
        # 16 --------------------------------------------------------------- L06
        {
            "points": 3, "topic": "replication", "calc": False,
            "blocks": [{"t": "b", "text": "Et webhotell ser at en bestemt video plutselig får svært mange forespørsler fra Asia (flash crowd). Hostingtjenesten oppretter derfor på eget initiativ en midlertidig kopi av videoen på en av sine servere i Singapore, og fjerner den når pågangen avtar. Hvilken type replikaplassering er dette?"}],
            "options": ["En server-initiert cache (server-initiated replica)",
                        "En permanent replika (permanent replica)",
                        "En klient-initiert cache (client-initiated cache)",
                        "Aktiv replikering (replicated state machine)"],
            "answer": 0,
            "why": "Kopien opprettes dynamisk av eieren av dataene (hostingtjenesten) for å møte etterspørselen, og det er en server-initiert cache, typisk brukt mot flash crowds. Permanente replikaer er det faste startsettet, som en klynge eller faste CDN-servere. Klient-initierte cacher, som en bedriftsproxy eller nettleser-cache, opprettes på klientsiden. Aktiv replikering handler om hvordan operasjoner utføres på replikaene, ikke om hvor de plasseres.",
        },
        # 17 --------------------------------------------------------------- L06 (calc)
        {
            "points": 4, "topic": "replication", "calc": True,
            "blocks": [
                {"t": "b", "text": "Hver melding i figuren multicastes til begge de to andre prosessene, og alle mottak er vist. Hver prosess leverer meldingene i den rekkefølgen de ankommer. Blant de fire garantiene upålitelig FIFO, pålitelig FIFO, upålitelig causal og pålitelig causal, hva er den sterkeste garantien utførelsen oppfyller?"},
                {"t": "svg", "scene": "P2-q17"},
            ],
            "options": OPTS_ORD,
            "answer": 3,
            "why": "P1 sender m1 før m3, og både P2 og P3 leverer m1 før m3 uten at noen melding mangler, så pålitelig FIFO holder. P2 leverer m1 før den sender m2, så m1 → m2, men P3 leverer m2 før m1. Dermed brytes både upålitelig causal (begge leveres, i feil rekkefølge) og pålitelig causal, og den sterkeste garantien som holder, er pålitelig FIFO.",
        },
        # 18 --------------------------------------------------------------- L06 (calc)
        {
            "points": 4, "topic": "replication", "calc": True,
            "blocks": [
                {"t": "b", "text": "Fire prosesser bruker de replikerte registrene x og y, som begge starter med verdien 0. Hver prosess utfører operasjonene sine fra venstre mot høyre, med returverdiene som vist. Er utførelsen sekvensielt konsistent (sequentially consistent), og hvorfor?"},
                {"t": "code", "text": _sc_code()},
            ],
            "options": OPTS_SC,
            "answer": 1,
            "why": "P4 leser x = 3 og så y = 0, så write(x, 3) må komme før write(y, 2). P3 leser y = 2 og så x = 1, så write(y, 2) må komme før lesingen av x = 1, som må komme før write(x, 3); ingen sammenfletting som respekterer programrekkefølgen, oppfyller begge kravene. Den foreslåtte «gyldige» rekkefølgen lar P4 lese y = 0 etter write(y, 2), at hver lesing returnerer en skrevet verdi er ikke nok, og at P2 leser den siste verdien av x, er helt lovlig.",
        },
        # 19 --------------------------------------------------------------- L07
        {
            "points": 3, "topic": "mobile-ubicomp", "calc": False,
            "blocks": [{"t": "b", "text": "Et møterom har ingen server som kan være katalog for tjenester. I stedet sender skjermen, skriveren og høyttaleren i rommet jevnlig ut beskrivelser av tjenestene sine som multicast. En bærbar PC som kommer inn, lytter på disse kunngjøringene og matcher dem mot det den leter etter. Hvilken løsning for oppdagelse (discovery) er dette?"}],
            "options": ["Katalogserver (som i Jini), der klientene multicaster for å finne katalogen",
                        "Serverløs oppdagelse med pull-modell, der klientene multicaster spørringene sine",
                        "Serverløs oppdagelse med push-modell, der tjenestene annonserer seg selv",
                        "Forhåndskonfigurert assosiasjon, der PC-en er satt opp på forhånd med adressene"],
            "answer": 2,
            "why": "Uten katalogserver samarbeider enhetene om oppdagelsen (serverløs oppdagelse). Når tjenestene selv jevnlig multicaster («annonserer») beskrivelsene sine og klientene kjører spørringene mot dem, er det push-modellen. I pull-modellen multicaster klienten forespørselen og de matchende enhetene svarer. Jini bruker en katalogserver, og en forhåndskonfigurert assosiasjon passer ikke med en PC som spontant kommer inn i rommet.",
        },
        # 20 --------------------------------------------------------------- L07
        {
            "points": 3, "topic": "mobile-ubicomp", "calc": False,
            "blocks": [{"t": "b", "text": "Et lagerselskap har to behov: (a) å identifisere hver pall automatisk når den passerer en port, uten batteri på pallen, og (b) å overvåke temperatur og fuktighet kontinuerlig over et stort utendørs område uten fast infrastruktur, der målingene videresendes mellom nodene til en sentral mottaker. Hvilken teknologi passer best til hvert behov?"}],
            "options": ["(a) passive RFID-brikker, (b) et trådløst sensornettverk (WSN)",
                        "(a) et trådløst sensornettverk, (b) aktive RFID-brikker som danner et multi-hop-nettverk",
                        "Passive RFID-brikker til begge, fordi de både identifiserer og måler omgivelsene",
                        "Et trådløst sensornettverk til begge, fordi sensornoder aldri trenger batteri"],
            "answer": 0,
            "why": "En passiv RFID-brikke er en elektronisk strekkode med en unik ID og ingen egen strømkilde: den sender ID-en sin når en leser sender ut et signal, og det passer til identifisering ved porten. Et WSN består av noder som selv måler omgivelsene og videresender data trådløst over flere hopp til en sink, og det passer til (b). RFID-brikker danner ikke multi-hop-nettverk og måler ikke miljøet, og sensornoder går vanligvis på batteri.",
        },
        # 21 --------------------------------------------------------------- L08
        {
            "points": 3, "topic": "comm-paradigms", "calc": False,
            "blocks": [{"t": "b", "text": "En sensor legger hver måling i en meldingskø i en meldingsorientert mellomvare (MOM) og fortsetter straks med neste måling, uten å vente på noe svar. Analyseprogrammet som leser køen, er bare i gang noen timer i døgnet, men får likevel alle målingene. Hvordan klassifiseres kommunikasjonen?"}],
            "options": ["Transient og synkron", "Transient og asynkron", "Persistent og synkron",
                        "Persistent og asynkron"],
            "answer": 3,
            "why": "Kommunikasjonen er persistent fordi mellomvaren lagrer meldingen til mottakeren er klar, slik at sender og mottaker ikke trenger å være aktive samtidig. Den er asynkron fordi senderen fortsetter straks etter at meldingen er levert til køen, uten å blokkere til meldingen er mottatt eller behandlet. Med transient kommunikasjon ville målingene gått tapt mens analyseprogrammet var nede, og med synkron kommunikasjon ville sensoren ventet.",
        },
        # 22 --------------------------------------------------------------- L08
        {
            "points": 3, "topic": "comm-paradigms", "calc": False,
            "blocks": [{"t": "b", "text": "I epidemisk spredning (gossip) med millioner av noder kjenner hver node vanligvis bare en liten, tilfeldig delmengde av de andre nodene (en partiell medlemsliste). Hva er begrunnelsen for dette, og hva er den viktigste risikoen?"}],
            "options": ["Partielle lister gir raskere spredning enn fullt medlemskap; risikoen er at samme melding sendes for mange ganger",
                        "Fullt medlemskap skalerer ikke i store systemer, men små lister kan begrense spredningen og dele nodene i partisjoner",
                        "Partielle lister er nødvendige for at push-pull skal fungere; risikoen er at noder blir «fjernet» (removed) for tidlig",
                        "Partielle lister gjør at feil må oppdages og meldinger sendes på nytt; risikoen er høyere forsinkelse"],
            "answer": 1,
            "why": "Det er ikke gjennomførbart at hver node kjenner alle andre i et stort system, så medlemslisten (størrelse L) holdes liten. Avveiningen er at mindre lister skalerer bedre, men kan begrense spredningen og gi en risiko for at nodene deles i partisjoner som ikke når hverandre. Push-pull virker også med fullt medlemskap. Gossip trenger nettopp ikke feildeteksjon eller retransmisjon, og listestørrelsen gjør ikke i seg selv spredningen raskere.",
        },
        # 23 --------------------------------------------------------------- L09
        {
            "points": 3, "topic": "p2p", "calc": False,
            "blocks": [{"t": "b", "text": "Målinger av et P2P-fildelingssystem viser at en stor andel av nodene kobler seg til og fra flere ganger i timen. Hva kalles fenomenet, og hvilken konsekvens har det for P2P-mellomvaren?"}],
            "options": ["Churn: overlayet må stadig reparere rutetabeller og leaf sets og replikere objekter for å holde dem tilgjengelige",
                        "Lastbalansering: mellomvaren må flytte nodenes GUID-er slik at alle får like mye trafikk",
                        "Churn: dette er bare et problem for ustrukturerte systemer, fordi en DHT alltid finner riktig node uansett hvem som er på",
                        "Partisjonering: systemet må stoppe skriving til objektene til nodene er tilbake"],
            "answer": 0,
            "why": "At noder ofte kommer og går, kalles churn, og å takle høy node- og objekt-churn er et av de ikke-funksjonelle kravene til P2P-mellomvare. Strukturerte overlays som Pastry må reparere rutetabeller og leaf sets og replikere objekter når noder forsvinner, så churn rammer også DHT-er. Lastbalansering og partisjonering er andre begreper og beskriver ikke at noder stadig kobler seg til og fra.",
        },
        # 24 --------------------------------------------------------------- L09 (calc)
        {
            "points": 4, "topic": "p2p", "calc": True,
            "blocks": [
                {"t": "b", "text": f"Et Pastry-nettverk bruker (forenklet) 16-bits GUID-er skrevet med fire heksadesimale sifre. Node A = {PASTRY_A:04X} mottar en melding adressert til D = {PASTRY_KEY:04X}. Leaf set til A er vist under. Til hvilken node videresender A meldingen?"},
                {"t": "table", "rows": [["Mindre enn A", "A", "Større enn A"],
                                        [", ".join(f"{g:04X}" for g in PASTRY_LEAF[:3]), f"{PASTRY_A:04X}",
                                         ", ".join(f"{g:04X}" for g in PASTRY_LEAF[3:])]]},
            ],
            "options": OPTS_PASTRY,
            "answer": 2,
            "why": "D = 7C40 ligger mellom den minste (7BC4) og den største (7C66) GUID-en i leaf set, så A videresender til noden som er numerisk nærmest D. Avstandene er |7C3E − 7C40| = 2, |7C4F − 7C40| = 15, |7C21 − 7C40| = 31 og |7C66 − 7C40| = 38. Nærmest er derfor 7C3E. 7C4F deler et lengre prefiks med D (7C4) og er etterfølgeren som Chord ville valgt, men innenfor leaf set velger Pastry den numerisk nærmeste noden.",
        },
        # 25 --------------------------------------------------------------- L10 (calc)
        {
            "points": 4, "topic": "paxos-transactions", "calc": True,
            "blocks": [
                {"t": "b", "text": f"I Basic Paxos har en forslagsstiller (proposer) med id {PAXOS_PREPARE[1]} sendt Prepare med tidsstempel T = {_ts(PAXOS_PREPARE)} til fem akseptorer, og ønsker selv å foreslå verdien «{PAXOS_OWN}». Tidsstempler {{N,id}} sammenlignes først på N og deretter på id. Den mottar disse Promise-svarene, som utgjør et flertall:"},
                {"t": "table", "rows": [["Akseptor", "Tidligere akseptert forslag i Promise"]] + [
                    [a, f"{_ts(t)}, verdi «{v}»" if t else "ingen (null)"] for a, t, v in PAXOS_PROMISES]},
                {"t": "p", "text": "Hvilken verdi må forslagsstilleren sende i Accept-meldingen?"},
            ],
            "options": OPTS_PAXOS,
            "answer": 3,
            "why": "Når minst ett Promise-svar inneholder en tidligere akseptert verdi, må forslagsstilleren bruke verdien med høyest tidsstempel, og ikke sitt eget ønske «gul». Sammenligner vi først N og så id, er {2,2} > {2,1} > {1,3}, så verdien blir «grønn». «Blå» får man ved å la lavest id vinne når N er lik, og «rød» ved å sammenligne id først.",
        },
        # 26 --------------------------------------------------------------- L10
        {
            "points": 3, "topic": "paxos-transactions", "calc": False,
            "blocks": [{"t": "b", "text": "Under en atomisk commit krasjer koordinatoren og én deltaker samtidig. Alle de gjenværende deltakerne har stemt ja og er i tilstanden Ready (usikker); ingen av dem har mottatt noen videre melding fra koordinatoren. Nettverket partisjoneres ikke. Hva er riktig når protokollen er 2PC sammenlignet med 3PC?"}],
            "options": ["2PC blokkerer; med 3PC kan de gjenværende trygt avbryte, for ingen kan ha committet uten at alle fikk pre-commit",
                        "Begge blokkerer, fordi den krasjede deltakeren kan ha committet før den krasjet, uansett protokoll",
                        "Ingen av dem blokkerer, fordi de gjenværende kan velge en ny koordinator som gjentar hele avstemningen",
                        "2PC blokkerer, men i 3PC kan de gjenværende trygt committe, siden alle de gjenværende deltakerne allerede har stemt ja"],
            "answer": 0,
            "why": "I 2PC kan en deltaker i Ready verken committe eller avbryte på egen hånd, fordi den krasjede deltakeren kan ha stemt nei eller allerede kjent utfallet, og da blokkerer protokollen. 3PC legger inn en pre-commit-runde: koordinatoren sender doCommit først når alle har bekreftet pre-commit, så hvis ingen av de gjenværende er i pre-commit, kan ingen ha committet, og avbrudd er trygt. Commit er ikke trygt, fordi den krasjede deltakeren kan ha stemt nei. 3PC blokkerer altså i færre tilfeller, men koster mer i normal drift.",
        },
        # 27 --------------------------------------------------------------- L11 (calc)
        {
            "points": 4, "topic": "multimedia", "calc": True,
            "blocks": [
                {"t": "b", "text": f"En kilde sender én lydpakke hvert {JIT_PERIOD}. ms: pakke i sendes ved tid {JIT_PERIOD}·(i − 1). Tabellen viser når pakkene ankommer mottakeren. Mottakeren bruker en avspillingsbuffer (playout buffer): den spiller av pakke 1 B ms etter at pakke 1 ankom, og deretter én pakke hvert {JIT_PERIOD}. ms. En pakke som ankommer senest på sitt avspillingstidspunkt, rekker det. Hva er den minste B som gjør at ingen pakke kommer for sent?"},
                {"t": "table", "rows": [["Pakke"] + [str(i + 1) for i in range(len(JIT_ARRIVAL))],
                                        ["Sendt (ms)"] + [str(JIT_PERIOD * i) for i in range(len(JIT_ARRIVAL))],
                                        ["Ankommet (ms)"] + [str(a) for a in JIT_ARRIVAL]]},
            ],
            "options": OPTS_JIT,
            "answer": 1,
            "why": "Pakke i spilles av ved 95 + B + 40·(i − 1) og ankommer ved 40·(i − 1) + forsinkelse, så kravet er B ≥ forsinkelse_i − 95. Forsinkelsene er 95, 110, 90, 140, 85, 90 og 90 ms, og den største (pakke 4) gir B = 140 − 95 = 45 ms. 140 ms ville vært svaret bare om avspillingen ble regnet fra sendetidspunktet, 55 ms er største minus minste forsinkelse, og 15 ms tar bare hensyn til pakke 2.",
        },
        # 28 --------------------------------------------------------------- L11
        {
            "points": 3, "topic": "multimedia", "calc": False,
            "blocks": [{"t": "b", "text": "Når båndbredden faller, reduserer en videotjeneste først strømmen fra 30 til 15 bilder per sekund, og hvis det ikke er nok, går den over fra farger til gråtoner. Hvilke to typer skalering (media scaling) brukes?"}],
            "options": ["Romlig skalering (spatial), deretter amplitudeskalering",
                        "Temporal skalering, deretter amplitudeskalering",
                        "Kvalitets-/SNR-skalering, deretter fargeromsskalering",
                        "Temporal skalering, deretter fargeromsskalering (color space)"],
            "answer": 3,
            "why": "Å redusere antall bilder per sekund er temporal skalering, og å gå fra farger til gråtoner er fargeromsskalering (lavere oppløsning i fargerommet). Amplitudeskalering reduserer fargedybden (antall biter) per piksel, men beholder fargene. Romlig skalering reduserer antall piksler per bilde, og kvalitets-/SNR-skalering filtrerer bort høye frekvenser.",
        },
        # 29 --------------------------------------------------------------- L12
        {
            "points": 3, "topic": "web-cloud-iot", "calc": False,
            "blocks": [{"t": "b", "text": "Et universitet bruker hierarkisk proxy-caching: en forespørsel går først til instituttets proxy, ved bom (miss) videre til universitetets proxy, deretter til den nasjonale proxyen og til slutt til webserveren. Hvilken påstand om denne løsningen er riktig?"}],
            "options": ["Ved bom spør instituttets proxy først proxyene til de andre instituttene på samme nivå",
                        "Forsinkelsen blir lavere for alle dokumenter, siden hvert nivå bare kan korte ned veien til webserveren",
                        "Den reduserer forsinkelse og trafikk for populære dokumenter, men øker forsinkelsen for dokumenter som ingen cache har",
                        "Proxyer høyere i hierarkiet trenger mindre lagringsplass, fordi de bare får forespørsler som de lavere nivåene ikke klarte"],
            "answer": 2,
            "why": "Populære dokumenter blir funnet i en cache nær klienten, og det sparer både tid og trafikk. Et dokument som ikke ligger i noen cache, må derimot gjennom alle nivåene før forespørselen når webserveren, så forsinkelsen øker. Proxyer høyt i hierarkiet betjener mange klienter og trenger mye lagringsplass. Å spørre naboproxyer på samme nivå er kooperativ proxy-caching.",
        },
        # 30 --------------------------------------------------------------- L12
        {
            "points": 3, "topic": "web-cloud-iot", "calc": False,
            "blocks": [{"t": "b", "text": "En skyleverandør kjører virtuelle maskiner for mange kunder på de samme fysiske serverne, og flytter og tildeler dem dynamisk etter hva kundene til enhver tid trenger, uten at kundene vet hvilken fysisk maskin de kjører på. Hvilken av de fem essensielle egenskapene til skytjenester beskriver dette best?"}],
            "options": ["Ressurspooling (resource pooling)", "Selvbetjening ved behov (on-demand self-service)",
                        "Bred nettverkstilgang (broad network access)", "Målt tjeneste (measured service)"],
            "answer": 0,
            "why": "Ressurspooling betyr at fysiske og virtuelle ressurser tildeles og omfordeles dynamisk mellom mange kunder etter behov. Selvbetjening handler om at kunden selv får tilgang til ressurser umiddelbart, uten menneskelig mellomledd. Bred nettverkstilgang handler om tilgang fra mange typer enheter og protokoller, og målt tjeneste om måling av hver kundes forbruk.",
        },
    ],
}
