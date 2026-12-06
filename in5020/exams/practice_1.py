"""Øvingseksamen 1 for IN5020: 30 flervalgsoppgaver i Inspera-stil.

Every calculation question keeps its scenario as data below; scenes() draws the figures from that
data and computed() recomputes each key from it (see scripts/exams.py).
"""
import heapq
from excal import Scene, GRAY, BLUE

# ---------------------------------------------------------------- scenario data

# Q5: byte order. A SPARC server (big-endian) marshals this 32-bit integer in its native order.
BYTE_VALUE = 1027

# Q11: Lamport clocks. event -> (process, x on the timeline); messages are (send event, receive event).
LAMPORT_EVENTS = {"a": ("p1", 130), "b": ("p1", 240), "c": ("p1", 590),
                  "d": ("p2", 110), "e": ("p2", 200), "f": ("p2", 280), "g": ("p2", 460),
                  "h": ("p3", 150), "i": ("p3", 440), "j": ("p3", 600)}
LAMPORT_MSGS = [("b", "i"), ("h", "f"), ("g", "c")]
LAMPORT_ASK = "c"

# Q12: vector clocks, 15 events and 6 messages.
VC_EVENTS = {"a": ("p1", 120), "b": ("p1", 250), "c": ("p1", 380), "d": ("p1", 500), "e": ("p1", 700),
             "f": ("p2", 100), "g": ("p2", 250), "h": ("p2", 330), "i": ("p2", 525), "j": ("p2", 640),
             "k": ("p3", 160), "l": ("p3", 290), "m": ("p3", 410), "n": ("p3", 480), "o": ("p3", 660)}
VC_MSGS = [("a", "g"), ("k", "b"), ("h", "m"), ("d", "o"), ("n", "i"), ("j", "e")]
VC_ASK = ("e", "o")
# label offsets (dx) so a label does not sit on an arrow leaving the event
LABEL_DX = {"g": 14, "j": -16, "f": 0}

# Q13: consistent cut. A run as a global sequence of (process index, kind, message).
CUT_RUN = [(0, "send", "m1"), (1, "local", None), (2, "send", "m2"), (1, "recv", "m1"), (0, "recv", "m2"),
           (1, "send", "m3"), (2, "local", None), (0, "local", None), (2, "recv", "m3"), (2, "send", "m4"),
           (1, "local", None), (0, "recv", "m4"), (1, "send", "m5"), (0, "recv", "m5")]
# each cut = number of events included on P1, P2, P3 (its frontier is the last included event)
CUTS = {"A": (4, 2, 4), "B": (3, 2, 3), "C": (4, 4, 3), "D": (3, 4, 4)}

# Q16: quorum-based replication
QUORUM_N, QUORUM_NR = 9, 2

# Q23: Pastry. A's GUID, leaf set, routing-table rows (row p = nodes sharing the first p hex digits with A).
PASTRY_A = "3B7A92"
PASTRY_LEAF = ["3B6F10", "3B7215", "3B7C08", "3B81E4"]
PASTRY_ROWS = {0: ["0F12A3", "1C40B7", "2A9E01", "4D2210", "7E3C55", "A1B0C4", "E9F033"],
               1: ["30A1C2", "35F007", "3D2E90", "3F8812"],
               2: ["3B1C77", "3B4A20", "3B94C1", "3BA0F2", "3BE512"]}
PASTRY_D = "3B9D47"

# Q25: Paxos timing. id, start time (sends Prepare), one-way latency to/from the acceptors, value.
PAXOS = [(1, 0, 30, "Rød"), (2, 25, 40, "Grønn"), (3, 130, 20, "Blå")]

# Q26: 2PC. Participant P's own state and the states its peers report (coordinator has crashed).
TPC = {"T1": ("ready", {"Q": "ready", "R": "init"}),
       "T2": ("ready", {"Q": "committed", "R": "unreachable"}),
       "T3": ("init", {}),
       "T4": ("ready", {"Q": "ready", "R": "unreachable"})}

# Q28: token bucket
TB_SIZE, TB_RATE, TB_BURST, TB_TICKS = 6, 2, 20, 6


# ---------------------------------------------------------------- calculations

def _clocks(events, msgs, kind):
    procs = sorted({p for p, _ in events.values()})
    idx = {p: i for i, p in enumerate(procs)}
    src = {r: s for s, r in msgs}
    for s, r in msgs: assert events[s][1] < events[r][1], f"arrow {s}->{r} must go left to right"
    local = {p: [0] * len(procs) if kind == "vc" else 0 for p in procs}
    clock, todo = {}, sorted(events, key=lambda e: events[e][1])
    while todo:
        e = next(e for e in todo if e not in src or src[e] in clock)
        p = events[e][0]
        if kind == "vc":
            v = local[p][:]
            if e in src: v = [max(a, b) for a, b in zip(v, clock[src[e]])]
            v[idx[p]] += 1
        else:
            v = max(local[p], clock[src[e]]) if e in src else local[p]
            v += 1
        clock[e] = local[p] = v
        todo.remove(e)
    return clock


def _vc_text(v): return "(" + ",".join(map(str, v)) + ")"


def _cut_history():
    v, sent, hist = [[0, 0, 0] for _ in range(3)], {}, [[], [], []]
    for p, kind, m in CUT_RUN:
        if kind == "recv": v[p] = [max(a, b) for a, b in zip(v[p], sent[m])]
        v[p][p] += 1
        if kind == "send": sent[m] = v[p][:]
        hist[p].append(tuple(v[p]))
    return hist


def _cut_fronts():
    hist = _cut_history()
    return {name: [hist[i][k - 1] for i, k in enumerate(c)] for name, c in CUTS.items()}


def _consistent(front):
    return all(front[i][j] <= front[j][j] for i in range(3) for j in range(3))


def _pastry_next():
    d, a = int(PASTRY_D, 16), int(PASTRY_A, 16)
    leaf = [int(x, 16) for x in PASTRY_LEAF]
    if min(leaf) <= d <= max(leaf):
        return min(PASTRY_LEAF + [PASTRY_A], key=lambda g: abs(int(g, 16) - d))
    p = next(k for k in range(6) if PASTRY_D[k] != PASTRY_A[k])
    hits = [g for g in PASTRY_ROWS[p] if g[:p] == PASTRY_A[:p] and g[p] == PASTRY_D[p]]
    assert len(hits) == 1
    return hits[0]


def _paxos():
    """Basic Paxos as in L10, three identical acceptors. Returns the decided value."""
    info = {pid: (lat, val) for pid, _, lat, val in PAXOS}
    q = [(start + lat, "prepare", pid, None) for pid, start, lat, _ in PAXOS]
    heapq.heapify(q)
    promised, acc_val, decided, accepted_vals, arrivals = 0, None, None, set(), []
    while q:
        t, kind, pid, carried = heapq.heappop(q)
        lat, own = info[pid]
        if kind in ("prepare", "accept"): arrivals.append(t)
        if kind == "prepare":
            if pid > promised:  # T={1,pid}; ignored if T <= any timestamp received before
                promised = pid
                heapq.heappush(q, (t + lat, "promise", pid, acc_val))  # promise carries the accepted value
        elif kind == "promise":  # use the previously accepted value if any, else its own
            heapq.heappush(q, (t + lat, "accept", pid, carried if carried is not None else own))
        elif kind == "accept":
            if not promised > pid:  # accept unless promised to a higher timestamp
                acc_val = carried
                accepted_vals.add(carried)
                if decided is None: decided = carried
    assert len(arrivals) == len(set(arrivals)), "two arrivals at the acceptors coincide"
    assert len(accepted_vals) <= 1
    return decided


def _tpc_action(own, peers):
    if own == "init": return "abort"  # has not voted: may abort unilaterally
    states = set(peers.values())
    if "committed" in states: return "commit"
    if states & {"aborted", "init"}: return "abort"
    return "blokkere"


def _token_bucket():
    tokens, queue, sent = TB_SIZE, TB_BURST, 0
    for tick in range(1, TB_TICKS + 1):
        if tick > 1: tokens = min(TB_SIZE, tokens + TB_RATE)
        n = min(tokens, queue)
        tokens, queue, sent = tokens - n, queue - n, sent + n
    return sent


def _fmt(n): return f"{n:,}".replace(",", " ")


def _match(qno, text_or_pred):
    opts = EXAM["questions"][qno - 1]["options"]
    pred = text_or_pred if callable(text_or_pred) else (lambda o: o == text_or_pred)
    hits = [i for i, o in enumerate(opts) if pred(o)]
    assert len(hits) == 1, (qno, hits)
    return hits[0]


def computed():
    out = {}
    be = BYTE_VALUE.to_bytes(4, "big")
    out[5] = _match(5, _fmt(int.from_bytes(be, "little")))
    lam = _clocks(LAMPORT_EVENTS, LAMPORT_MSGS, "lamport")
    out[11] = _match(11, f"{lam[LAMPORT_ASK]}")
    vc = _clocks(VC_EVENTS, VC_MSGS, "vc")
    out[12] = _match(12, f"{VC_ASK[0]} = {_vc_text(vc[VC_ASK[0]])} og {VC_ASK[1]} = {_vc_text(vc[VC_ASK[1]])}")
    good = [name for name, f in _cut_fronts().items() if _consistent(f)]
    assert len(good) == 1
    out[13] = _match(13, f"Snitt {good[0]}")
    nw = next(w for w in range(1, QUORUM_N + 1) if 2 * w > QUORUM_N and w + QUORUM_NR > QUORUM_N)
    out[16] = _match(16, f"N_W = {nw}")
    out[23] = _match(23, lambda o: o.startswith(_pastry_next()))
    out[25] = _match(25, _paxos())
    out[26] = _match(26, ", ".join(f"{t}: {_tpc_action(*TPC[t])}" for t in sorted(TPC)))
    out[28] = _match(28, f"{_token_bucket()} pakker")
    return out


# ---------------------------------------------------------------- figures

YS = {"p1": 80, "p2": 190, "p3": 300}


def _timeline_scene(events, msgs, label_dx=None):
    label_dx = label_dx or {}
    s = Scene()
    for p, y in YS.items():
        s.text(42, y - 12, p, 18)
        s.line(80, y, 730, y, color=GRAY)
    for e, (p, x) in events.items():
        y = YS[p]
        s.dot(x, y)
        dx = label_dx.get(e, 0)
        if p == "p3": s.text(x + dx, y + 12, e, 20, BLUE)
        else: s.text(x + dx, y - 36, e, 20, BLUE)
    for snd, rcv in msgs:
        (ps, xs), (pr, xr) = events[snd], events[rcv]
        assert xs < xr
        if {ps, pr} == {"p1", "p3"}:  # crossing p2: keep clear of p2's events
            xc = xs + (xr - xs) / 2
            for e, (p, x) in events.items():
                if p == "p2": assert abs(x - xc) >= 20, (snd, rcv, e)
        s.arrow(xs, YS[ps], xr, YS[pr])
    return s


def scenes():
    return {"P1-q11": _timeline_scene(LAMPORT_EVENTS, LAMPORT_MSGS),
            "P1-q12": _timeline_scene(VC_EVENTS, VC_MSGS, LABEL_DX)}


# ---------------------------------------------------------------- questions

def _cut_rows():
    rows = [["Snitt", "Siste hendelse på P1", "Siste hendelse på P2", "Siste hendelse på P3"]]
    for name, front in _cut_fronts().items():
        rows.append([name] + [_vc_text(v) for v in front])
    return rows


def _pastry_rows():
    return [["Tabell hos A = 3B7A92", "Noder (GUID)"],
            ["Leaf set (l = 2)", ", ".join(PASTRY_LEAF)],
            ["Rad 0 (deler ingen sifre med A)", ", ".join(PASTRY_ROWS[0])],
            ["Rad 1 (deler prefikset 3)", ", ".join(PASTRY_ROWS[1])],
            ["Rad 2 (deler prefikset 3B)", ", ".join(PASTRY_ROWS[2])]]


STATE_NO = {"ready": "har stemt Ja og venter (Ready)", "init": "har ikke fått CanCommit? ennå (Init)",
            "committed": "har mottatt DoCommit og er Committed", "unreachable": "svarer ikke (ukjent tilstand)"}


def _tpc_rows():
    rows = [["Transaksjon", "P selv", "Det P får vite fra de andre deltakerne"]]
    for t in sorted(TPC):
        own, peers = TPC[t]
        rows.append([t, STATE_NO[own], "; ".join(f"{q} {STATE_NO[s]}" for q, s in peers.items()) or "ingen svarer"])
    return rows


Q = []

# ---- L01
Q.append({
    "points": 3, "topic": "intro", "calc": False,
    "blocks": [
        {"t": "b", "text": "Hvilken kombinasjon av distribusjonstransparenser (distribution transparency: access, location, concurrency, replication, failure …) passer best til de tre situasjonene?"},
        {"t": "ol", "items": [["(i)", " To klienter oppdaterer samme delte konto samtidig, men hver av dem ser resultatet som om den var alene om kontoen."],
                              ["(ii)", " En melding som går tapt, sendes automatisk på nytt av mellomvaren, og applikasjonen merker ingenting."],
                              ["(iii)", " En klient leser et dokument som finnes i tre kopier på ulike servere, uten å vite at det finnes mer enn én kopi."]]},
    ],
    "options": ["(i) replikering, (ii) feil, (iii) samtidighet",
                "(i) samtidighet, (ii) replikering, (iii) lokasjon",
                "(i) samtidighet, (ii) feil, (iii) replikering",
                "(i) tilgang (access), (ii) feil, (iii) lokasjon"],
    "answer": 2,
    "why": "Samtidighetstransparens skjuler at en ressurs deles av flere brukere samtidig, feiltransparens skjuler feil og gjenoppretting (her en tapt melding som sendes på nytt), og replikeringstransparens skjuler at det finnes flere kopier. Tilgangstransparens gjelder ulik datarepresentasjon og måten ressursen aksesseres på, og lokasjonstransparens gjelder hvor ressursen befinner seg, så ingen av dem beskriver (i) eller (iii).",
})
Q.append({
    "points": 3, "topic": "intro", "calc": False,
    "blocks": [{"t": "b", "text": "Et forskningsprosjekt kobler sammen datamaskiner fra fem universiteter. Maskinene har ulik maskinvare og ulike operativsystemer, og hvert universitet administrerer sine egne maskiner. Prosjektet bruker den samlede regnekraften til store beregninger. Hvilken type distribuert system er dette?"}],
    "options": ["Et grid-system (grid computing system)",
                "Et klyngesystem (cluster computing system)",
                "Et system for integrasjon av forretningsapplikasjoner (enterprise application integration)",
                "Et gjennomgripende (pervasive) system"],
    "answer": 0,
    "why": "Grid-systemer er en føderasjon av autonome og heterogene datamaskiner (maskinvare, OS) fordelt over flere administrative domener, som SETI@home. En klynge består av like maskiner som kjører samme OS, er tett koblet og styres av en master-node. Enterprise application integration handler om å la eksisterende forretningsapplikasjoner utveksle informasjon, og pervasive systemer om mobile og innebygde enheter i omgivelsene våre.",
})

# ---- L02
Q.append({
    "points": 3, "topic": "system-models", "calc": False,
    "blocks": [
        {"t": "b", "text": "Hvilken type systemmodell beskriver hver av de tre beskrivelsene?"},
        {"t": "ol", "items": [["(i)", " 40 PC-er i ett rack, koblet sammen med 10 Gbit/s Ethernet, pluss en ruter mot Internett."],
                              ["(ii)", " Klienter går via en proxy-server med cache, og nettleseren laster ned mobil kode fra web-serveren."],
                              ["(iii)", " Meldinger kan bli forsinket vilkårlig lenge, og en prosess kan krasje uten at andre kan oppdage det sikkert."]]},
    ],
    "options": ["(i) arkitekturmodell, (ii) fysisk modell, (iii) fundamental modell",
                "(i) fysisk modell, (ii) fundamental modell, (iii) arkitekturmodell",
                "(i) fysisk modell, (ii) arkitekturmodell, (iii) arkitekturmodell",
                "(i) fysisk modell, (ii) arkitekturmodell, (iii) fundamental modell"],
    "answer": 3,
    "why": "En fysisk modell beskriver maskinvaren: datamaskiner, enheter og nettet mellom dem (i). En arkitekturmodell beskriver komponentene, rollene deres og plasseringsstrategier som proxy-server og mobil kode (ii). Antakelser om forsinkelser (asynkront system) og om krasj hører til de fundamentale modellene, nemlig interaksjons- og feilmodellen (iii).",
})
Q.append({
    "points": 3, "topic": "system-models", "calc": False,
    "blocks": [{"t": "b", "text": "Prosess p kaller send(m), og kallet returnerer uten feil. På grunn av en feil i p sitt operativsystem blir m likevel aldri lagt i p sin utgående meldingsbuffer (outgoing message buffer). Kanalen og mottakeren fungerer som de skal. Hvilken feilklasse er dette?"}],
    "options": ["Utelatelse i kanalen (channel omission)",
                "Send-utelatelse (send omission)",
                "Mottaksutelatelse (receive omission)",
                "Fail-stop"],
    "answer": 1,
    "why": "Send omission er definert som at en prosess fullfører en send-operasjon, men meldingen havner ikke i den utgående bufferen. Channel omission er når meldingen ligger i den utgående bufferen men aldri kommer frem til den inngående, og receive omission er når meldingen ligger i den inngående bufferen men prosessen ikke mottar den. Fail-stop betyr at prosessen stanser for godt, mens p her fortsetter å kjøre.",
})

# ---- L03
Q.append({
    "points": 4, "topic": "object-based", "calc": True,
    "blocks": [{"t": "b", "text": f"En SPARC-server (big-endian) returnerer det 32-biters heltallet {BYTE_VALUE} i et RPC-svar og marshaller det i sin egen byte-rekkefølge. En Intel-klient (little-endian) tolker de fire bytene i den rekkefølgen de kommer, uten noen datakonvertering. Hvilken desimalverdi får klienten?"}],
    "options": [_fmt(67305472), _fmt(BYTE_VALUE), _fmt(197632), _fmt(50593792)],
    "answer": 3,
    "why": "1027 = 0x00000403, så SPARC sender bytene [00 00 04 03] med den mest signifikante byten først. Intel tolker første byte som den minst signifikante, altså 0x03040000 = 3·16 777 216 + 4·65 536 = 50 593 792. 1027 får man bare med konvertering (f.eks. en felles ekstern datarepresentasjon), og 67 305 472 = 0x04030000 får man hvis man snur rekkefølgen feil.",
})
Q.append({
    "points": 3, "topic": "object-based", "calc": False,
    "blocks": [{"t": "b", "text": "I et RPC-system sender klientens stub forespørselen på nytt hvis svaret ikke kommer innen en tidsfrist. Serveren gjenkjenner duplikater ved hjelp av forespørsels-ID, og for en duplikat sender den det lagrede svaret fra historikken i stedet for å utføre prosedyren igjen. Hvilken kallsemantikk (call semantics) gir dette, og hva betyr det for den ikke-idempotente operasjonen «trekk 100 kr fra konto»?"}],
    "options": ["At-least-once: trekket kan bli utført flere ganger, fordi forespørselen kan komme frem flere ganger",
                "At-most-once: trekket utføres høyst én gang, selv om forespørselen kommer frem flere ganger",
                "Maybe: trekket utføres én gang eller aldri, fordi forespørsler aldri sendes på nytt",
                "Exactly-once: trekket er garantert utført nøyaktig én gang, også hvis serveren krasjer underveis"],
    "answer": 1,
    "why": "Gjentatte forespørsler kombinert med duplikatfiltrering og ny sending av lagret svar gir at-most-once: prosedyren utføres én gang eller ikke i det hele tatt, så et ikke-idempotent trekk blir aldri doblet. At-least-once får man når serveren utfører prosedyren på nytt for hver duplikat, og maybe når klienten ikke sender på nytt. Ingen av disse mekanismene kan garantere exactly-once hvis serveren krasjer.",
})
Q.append({
    "points": 3, "topic": "object-based", "calc": False,
    "blocks": [{"t": "b", "text": "I Java RMI holder serveren for hvert fjernobjekt B rede på hvilke klientprosesser som har en fjernobjektreferanse (remote object reference) til B, og klientene melder fra med addRef(B) og removeRef(B). En klient som holder en referanse til B, krasjer uten å kalle removeRef(B). Hvordan hindrer den distribuerte søppelinnsamlingen (distributed garbage collection) at B blir holdt i live for alltid?"}],
    "options": ["Serveren gir klienten et lease på referansen for en begrenset tid; fornyes det ikke før det løper ut, regnes referansen som fjernet",
                "Klientens proxy kaller removeRef(B) automatisk fra en finally-blokk når klientprosessen krasjer",
                "Serveren frigjør B straks det ikke har vært noe kall til B på en stund, uansett hvem som har referanser",
                "B blir aldri frigjort; dette er en kjent begrensning ved referansetelling som Java RMI ikke håndterer"],
    "answer": 0,
    "why": "Java RMI bruker leases: en referanse gjelder bare i en begrenset periode fra addRef, og klienten må fornye den; når leaset utløper uten fornyelse, fjerner serveren klienten fra mengden av holdere, og når mengden er tom kan B samles inn av den lokale søppelinnsamleren. En krasjet prosess kan ikke kjøre noen finally-blokk, og å frigjøre et objekt bare fordi det ikke er brukt på en stund ville bryte referanser som fortsatt er gyldige.",
})

# ---- L04
Q.append({
    "points": 3, "topic": "components-web", "calc": False,
    "blocks": [{"t": "b", "text": "Hvilken påstand om programvarekomponenter sammenlignet med objekter stemmer med sammenligningen i forelesningen?"}],
    "options": ["Komponenter gjenbrukes først og fremst gjennom arv fra store klassebiblioteker, mens objekter gjenbrukes gjennom komposisjon",
                "Komponenter er bare en implementasjonsteknologi, mens objekter er en teknologi for pakking og distribusjon",
                "Komponenter settes sammen via grensesnitt (komposisjon) og gir løs kobling og gjenbruk i det store; objekter gir tett kobling",
                "Komponenter kan ikke ha påkrevde grensesnitt (required interfaces); de kan bare tilby metoder"],
    "answer": 2,
    "why": "Forelesningens tabell stiller komponenter (grensesnitt og komposisjon, pakking og distribusjon, løs kobling og gjenbruk i det store) opp mot objekter (klasser, typehierarkier og arv, implementasjonsteknologi, tett kobling). De to første alternativene bytter om på egenskapene. En komponentmodell har nettopp både tilbudte og påkrevde grensesnitt (provided og required methods).",
})
Q.append({
    "points": 3, "topic": "components-web", "calc": False,
    "blocks": [{"t": "b", "text": "En utvikler skriver en EJB-bønne (bean) som bare inneholder forretningslogikk. Hvilke transaksjoner og sikkerhetsroller bønnen skal ha, beskrives i en XML-basert deployment descriptor (eller med annotasjoner). Hva er riktig om denne løsningen?"}],
    "options": ["Deployment descriptoren er et IDL-grensesnitt som kompilatoren bruker til å generere klientstubber og skjeletter for bønnen",
                "Containeren leser beskrivelsen og leverer selv transaksjoner, sikkerhet og livssyklus, så de kan endres uten å endre koden",
                "Deployment descriptoren erstatter containeren, slik at bønnen kan kjøres direkte i en vanlig JVM uten applikasjonsserver",
                "Beskrivelsen er en WSDL-binding som forteller hvilken protokoll klientene skal bruke"],
    "answer": 1,
    "why": "Deployment-modellen beskriver installasjon og konfigurasjon av komponenter; containeren i applikasjonsserveren bruker den til å levere livssyklusstyring, transaksjoner og sikkerhet (implisitt mellomvare), slik at utvikleren bare skriver logikken. IDL og WSDL beskriver grensesnitt og tilgang, ikke konfigurasjonen av container-tjenester, og uten container finnes det ingen som leverer tjenestene.",
})
Q.append({
    "points": 3, "topic": "components-web", "calc": False,
    "blocks": [
        {"t": "b", "text": "Dette Flask-API-et er ment å være RESTful, men bryter med en sentral REST-begrensning. Hvilket alternativ beskriver problemet best?"},
        {"t": "code", "text": "@app.route(\"/api\", methods=[\"POST\"])\ndef api():\n    req = request.get_json()\n    if req[\"op\"] == \"getBook\":\n        return jsonify(books[req[\"id\"]])\n    if req[\"op\"] == \"addBook\":\n        books[req[\"id\"]] = req[\"book\"]\n        return jsonify({\"ok\": True}), 201\n    if req[\"op\"] == \"deleteBook\":\n        del books[req[\"id\"]]\n        return jsonify({\"ok\": True}), 200"},
    ],
    "options": ["API-et returnerer JSON; et RESTful API må returnere XML",
                "Statuskoden 201 er ikke tillatt i REST; alle vellykkede kall skal returnere 200 OK uansett hvilken operasjon det er",
                "Serveren lagrer bøkene i minnet; REST krever at serveren ikke har noen tilstand overhodet, heller ikke ressursene",
                "Alt tunneleres gjennom POST /api med et operasjonsnavn i kroppen; bøkene har ingen egne URL-er, og GET/PUT/DELETE brukes ikke"],
    "answer": 3,
    "why": "I REST er hver ressurs identifisert med sin egen URL (f.eks. /books/<id>) og manipuleres med et begrenset sett veldefinerte HTTP-operasjoner; her tunneleres RPC-lignende operasjoner gjennom POST /api. JSON er et helt vanlig innholdsformat i REST, og 201 Created er riktig svar på opprettelse. Statelessness betyr at serveren ikke lagrer klientens sesjonstilstand mellom forespørsler, ikke at den ikke kan lagre ressursene.",
})

# ---- L05
Q.append({
    "points": 4, "topic": "time-coordination", "calc": True,
    "blocks": [
        {"t": "b", "text": f"Prosessene bruker Lamport-klokker (logical clocks). Alle klokker starter på 0. Før hver hendelse (også sending og mottak) øker prosessen klokken med 1; en melding bærer avsenderens klokkeverdi, og ved mottak settes klokken først til max(egen verdi, mottatt verdi). Hva er Lamport-tidsstempelet til hendelse {LAMPORT_ASK}?"},
        {"t": "svg", "scene": "P1-q11"},
    ],
    "options": ["5", "4", "6", "3"],
    "answer": 0,
    "why": "p3: h = 1 (sender til f). p2: d = 1, e = 2, f = max(2, 1) + 1 = 3, g = 4 (sender 4 til c). p1: a = 1, b = 2, og c = max(2, 4) + 1 = 5. 3 får man ved bare å telle hendelsene på p1, og 4 ved å glemme økningen etter max ved mottak.",
})
Q.append({
    "points": 4, "topic": "time-coordination", "calc": True,
    "blocks": [
        {"t": "b", "text": "Hver prosess har en vektorklokke (vector clock) som starter på (0,0,0), med komponentene i rekkefølgen (p1, p2, p3). Regn ut vektorklokkene til hendelsene e og o."},
        {"t": "svg", "scene": "P1-q12"},
    ],
    "options": ["e = (5,5,1) og o = (4,3,5)", "e = (5,5,4) og o = (4,0,5)",
                "e = (5,5,4) og o = (4,3,5)", "e = (5,5,1) og o = (4,0,5)"],
    "answer": 2,
    "why": "p3: k = (0,0,1), l = (0,0,2), m mottar h = (1,3,0) og blir (1,3,3), n = (1,3,4). p2: f = (0,1,0), g = (1,2,0), h = (1,3,0), i mottar n og blir (1,4,4), j = (1,5,4). p1: a = (1,0,0), b = (2,0,1), c = (3,0,1), d = (4,0,1), e mottar j og blir (5,5,4); o mottar d og blir max((1,3,4),(4,0,1)) + 1 på p3 = (4,3,5). (5,5,1) glemmer at j kjenner n via i (avhengighet gjennom flere meldinger), og (4,0,5) glemmer at o allerede kjenner h via m.",
})
Q.append({
    "points": 4, "topic": "time-coordination", "calc": True,
    "blocks": [
        {"t": "b", "text": "Tre prosesser P1, P2 og P3 bruker vektorklokker. Tabellen viser fire snitt (cuts) i samme kjøring; for hvert snitt er vektorklokken til den siste hendelsen som er med på hver prosess oppgitt. Hvilket snitt er konsistent?"},
        {"t": "table", "rows": _cut_rows()},
    ],
    "options": ["Snitt A", "Snitt B", "Snitt C", "Snitt D"],
    "answer": 3,
    "why": "Et snitt er konsistent hvis ingen prosess har sett flere hendelser fra P_j enn snittet tar med fra P_j, dvs. V_i[j] ≤ V_j[j] for alle i, j. A: klokken til P1 har 3 i P2-komponenten, men snittet tar bare med 2 hendelser på P2. B: klokken til P3 har 3 i P2-komponenten, men P2 er bare med til 2. C: klokken til P1 har 4 i P3-komponenten, men P3 er bare med til 3, så P1 har mottatt en melding som ikke er sendt i snittet. D oppfyller alle ulikhetene.",
})
Q.append({
    "points": 3, "topic": "time-coordination", "calc": False,
    "blocks": [{"t": "b", "text": "En «konsensusprotokoll» lar hver prosess bestemme seg for verdien 0 umiddelbart, uten å sende meldinger og uansett hvilken startverdi prosessen har. Hvilken av konsensusegenskapene fra forelesningen bryter den?"}],
    "options": ["Agreement: to feilfrie prosesser kan bestemme seg for ulike verdier",
                "Termination: ingen feilfri prosess kommer noen gang frem til en beslutning",
                "Integrity (validity / non-triviality): starter alle feilfrie med 1, må 1 være eneste mulige beslutning",
                "Ingen av dem; protokollen løser konsensus fordi alle prosesser er enige og alle bestemmer seg straks"],
    "answer": 2,
    "why": "Alle bestemmer seg (termination holder) og alle velger 0 (agreement holder). Integritet krever at hvis alle feilfrie prosesser starter med samme verdi v, er v den eneste mulige beslutningen; når alle starter med 1, bryter beslutningen 0 dette. Derfor løser protokollen ikke konsensus.",
})
Q.append({
    "points": 3, "topic": "time-coordination", "calc": False,
    "blocks": [
        {"t": "b", "text": "To prosesser P og Q har FIFO-kanaler i begge retninger og kjører Chandy–Lamport-snapshot. P har 70 kr og Q har 50 kr. Hendelsene skjer i denne rekkefølgen:"},
        {"t": "ol", "items": [["1.", " Q sender 20 kr til P (Q har nå 30 kr)."],
                              ["2.", " P registrerer tilstanden sin og sender en markør til Q."],
                              ["3.", " Q mottar markøren, registrerer tilstanden sin og sender en markør til P."],
                              ["4.", " P mottar de 20 kronene fra Q."],
                              ["5.", " P mottar markøren fra Q."]]},
        {"t": "p", "text": "Hva registreres som tilstanden til kanalen Q→P, og hva blir totalsummen i snapshotet?"},
    ],
    "options": ["Q→P = { } og totalt 100 kr",
                "Q→P = {20 kr} og totalt 120 kr",
                "Q→P = {20 kr} og totalt 140 kr",
                "Q→P = { } og totalt 120 kr, fordi P registrerte 90 kr"],
    "answer": 1,
    "why": "P registrerte 70 kr og Q 30 kr. Etter at P registrerte seg, logger den meldinger på Q→P til markøren fra Q kommer; de 20 kronene ble sendt før Q registrerte seg og ankommer før markøren (FIFO), så kanalen Q→P = {20 kr}. Totalt 70 + 30 + 20 = 120 kr, som bevarer pengene. P registrerte sin tilstand før pengene kom, så 90 kr er feil, og å telle de 20 både i P og i kanalen gir 140.",
})

# ---- L06
Q.append({
    "points": 4, "topic": "replication", "calc": True,
    "blocks": [{"t": "b", "text": f"Et dataelement er replikert på N = {QUORUM_N} servere med kvorumbasert replikering (quorum-based replication). For å gjøre lesing billig bruker man lesekvorum med N_R = {QUORUM_NR} replikaer. Hva er den minste størrelsen N_W på skrivekvorumet som sikrer både at hvert lesekvorum overlapper hvert skrivekvorum, og at to skrivekvorum alltid overlapper hverandre?"}],
    "options": ["N_W = 8", "N_W = 5", "N_W = 7", "N_W = 9"],
    "answer": 0,
    "why": "To skrivekvorum overlapper når 2·N_W > N, dvs. N_W ≥ 5, og lese- og skrivekvorum overlapper når N_R + N_W > N, dvs. N_W > 9 − 2 = 7. Begge krav gir N_W = 8. N_W = 5 oppfyller bare skrivekravet, N_W = 7 gir N_R + N_W = N (ett lesekvorum kan ligge helt utenfor), og N_W = 9 virker, men er ikke minst.",
})
Q.append({
    "points": 4, "topic": "replication", "calc": False,
    "blocks": [{"t": "b", "text": "En gruppe bruker view-synkron gruppekommunikasjon (view synchrony). I view v1 = {p, q, r} multicaster r meldingen m og krasjer rett etterpå. p leverer m i v1 og installerer deretter v2 = {p, q}. q installerer også v2. Hva krever view synchrony om q?"}],
    "options": ["q kan levere m i v2, så lenge den leverer m før neste view-endring",
                "q trenger ikke levere m, fordi avsenderen r har krasjet og m derfor aldri ble stabil i gruppen",
                "q må levere m i v1, før den installerer v2 (om nødvendig etter at m sendes på nytt til q)",
                "p må trekke tilbake leveringen av m, siden q ikke har mottatt m før r krasjet"],
    "answer": 2,
    "why": "Hvis p leverer m i v(g) og senere v(g'), må hver prosess q som leverer både v(g) og v(g') også levere m i v(g); og hvis to prosesser leverer m, gjør de det i samme view. Siden q er med i både v1 og v2, må q levere m i v1, noe som kan kreve at manglende meldinger sendes på nytt. Levering i v2 bryter kravet om samme view, og leveringer trekkes aldri tilbake.",
})

# ---- L07
Q.append({
    "points": 3, "topic": "mobile-ubicomp", "calc": False,
    "blocks": [{"t": "b", "text": "En bruker sitter i ro i et smart møterom. En programvareagent som kjørte på brukerens laptop, flytter seg (migrerer) til romserveren for å styre projektoren derfra, mens laptopen blir liggende i rommet. Hvilken form for bevegelse i et smart rom (smart space) er dette?"}],
    "options": ["Logisk mobilitet (logical mobility)",
                "Fysisk mobilitet (physical mobility)",
                "En tjeneste som forsvinner (service disappearance)",
                "Volatil tilkobling (volatile connectivity)"],
    "answer": 0,
    "why": "Logisk mobilitet er at programvare (en prosess eller agent) flytter seg mellom enheter, mens fysisk mobilitet er at en enhet fysisk beveger seg inn i eller ut av rommet; her står laptopen i ro. Ingen tjeneste forsvinner fra rommet, og volatil tilkobling handler om varierende båndbredde, forsinkelse og frakobling i trådløse nett, ikke om at programvare flytter seg.",
})
Q.append({
    "points": 3, "topic": "mobile-ubicomp", "calc": False,
    "blocks": [{"t": "b", "text": "Hvilket av følgende er IKKE et av kravene til en oppdagelsestjeneste (discovery service) i et smart space?"}],
    "options": ["Tjenestenes attributter kan bli bestemt under kjøring",
                "Oppdagelse må være mulig uten en eksisterende infrastruktur som kan huse en oppdagelsestjeneste",
                "Registrerte tjenester kan forsvinne spontant",
                "Alle tjenester må registreres av en administrator i et sentralt register før de kan brukes"],
    "answer": 3,
    "why": "Forelesningen lister kravene: attributter bestemmes under kjøring, oppdagelse uten forhåndsetablert infrastruktur, at registrerte tjenester kan forsvinne spontant, og at protokollene må spare energi og båndbredde. Et sentralt, manuelt vedlikeholdt register strider mot både spontan samhandling og volatiliteten i et smart space.",
})

# ---- L08
Q.append({
    "points": 3, "topic": "comm-paradigms", "calc": False,
    "blocks": [{"t": "b", "text": "En bestillingstjeneste sender i dag meldinger med put(msg, \"ordre-kø\") i en meldingsorientert mellomvare (MOM), og lagertjenesten henter dem med get når den er oppe. Man vurderer å gå over til innholdsbasert publish/subscribe. Hvilken egenskap får man da som MOM ikke allerede ga?"}],
    "options": ["Tidsfrakobling (time decoupling): avsender og mottaker trenger ikke være aktive på samme tidspunkt",
                "Persistens: meldinger lagres til mottakeren henter dem",
                "Full romfrakobling (space decoupling): avsenderen trenger ikke kjenne noe kønavn, fordi adresseringen skjer via innhold",
                "Synkron levering: avsenderen blokkeres til mottakeren har mottatt og ferdigbehandlet meldingen"],
    "answer": 2,
    "why": "MOM er persistent og gir full tidsfrakobling, men bare delvis romfrakobling, fordi avsenderen må kjenne et logisk kønavn. Innholdsbasert pub/sub adresserer via innholdet og gir full romfrakobling. Synkron levering er det motsatte av frakobling og er ikke noe pub/sub tilbyr.",
})
Q.append({
    "points": 3, "topic": "comm-paradigms", "calc": False,
    "blocks": [
        {"t": "b", "text": "I et innholdsbasert publish/subscribe-system har hver hendelse attributtene pris og volum. Tre abonnenter har disse abonnementene:"},
        {"t": "ol", "items": [["S1:", " pris ∈ [10, 20] og volum ≥ 500"],
                              ["S2:", " pris < 15"],
                              ["S3:", " pris ∈ [12, 30] og volum ∈ [100, 400]"]]},
        {"t": "p", "text": "Hendelsen (pris = 14, volum = 450) publiseres. Hvem får den levert?"},
    ],
    "options": ["Bare S2", "S1 og S2", "S2 og S3", "Alle tre"],
    "answer": 0,
    "why": "En hendelse er et punkt i hendelsesrommet, og et abonnement er en kuboide (et område med intervaller); hendelsen leveres til abonnementer som inneholder punktet. S1 feiler på volum (450 < 500), S3 feiler på volum (450 > 400), og bare S2 (14 < 15) matcher.",
})

# ---- L09
Q.append({
    "points": 3, "topic": "p2p", "calc": False,
    "blocks": [{"t": "b", "text": "Hvilken påstand sammenligner oppslag (lookup) i Napster og i Pastry riktig?"}],
    "options": ["Napster sender spørringen til alle naboer (flooding), mens Pastry slår opp i en sentral indeks",
                "Napster spør én sentral indeksserver (flaskehals og enkelt feilpunkt); Pastry har ingen sentral enhet og ruter i O(log N) steg",
                "Begge bruker en sentral indeks, men Pastry replikerer den på alle noder slik at hvert oppslag tar ett steg",
                "I Napster lastes filene ned fra den sentrale serveren, mens filene i Pastry sendes hopp for hopp langs ruten oppslaget tok"],
    "answer": 1,
    "why": "I Napster spør klienten den sentrale indeksen om hvem som har filen og laster den deretter ned direkte fra en annen peer; indeksen er sentralisert og begrenser skalerbarhet og feiltoleranse. Pastry er en DHT uten sentral enhet der GUID-er rutes i O(log N) steg. Flooding er Gnutella-stil, og Napster lastet aldri filer fra serveren.",
})
Q.append({
    "points": 4, "topic": "p2p", "calc": True,
    "blocks": [
        {"t": "b", "text": f"Node A har GUID {PASTRY_A} (heksadesimalt, forkortet). A mottar en melding adressert til D = {PASTRY_D}. Tabellen viser A sitt leaf set og de delene av rutingtabellen som er relevante. Hvilken node videresender A meldingen til, etter Pastrys rutingalgoritme?"},
        {"t": "table", "rows": _pastry_rows()},
    ],
    "options": ["3BA0F2, fordi den er den numerisk nærmeste av alle nodene A kjenner",
                "3B81E4, fordi den er det største elementet i leaf set",
                "A leverer meldingen selv, fordi D ligger innenfor leaf set",
                "3B94C1, fordi den står i rad 2, kolonne 9"],
    "answer": 3,
    "why": "Leaf set dekker 3B6F10–3B81E4, og D = 3B9D47 ligger utenfor, så A bruker rutingtabellen. Felles prefiks med A er 3B (p = 2), og neste siffer i D er 9, så meldingen går til R[2][9] = 3B94C1, som deler prefikset 3B9 med D. 3BA0F2 er riktignok numerisk nærmest (differanse 0x3AB mot 0x886), men det brukes bare når R[p][i] er tom.",
})

# ---- L10
Q.append({
    "points": 3, "topic": "paxos-transactions", "calc": False,
    "blocks": [{"t": "b", "text": "En akseptor i Basic Paxos har tidligere akseptert verdien x med tidsstempel {2, P1}, og har senere gitt et løfte (promise) til tidsstempel {3, P2}. Nå mottar den Prepare med tidsstempel {4, P3}. Hva svarer akseptoren?"}],
    "options": ["Promise({4, P3}) med det tidligere aksepterte forslaget: tidsstempel {2, P1} og verdien x",
                "Promise({4, P3}) med {3, P2}, det høyeste tidsstempelet den har gitt løfte til",
                "Ingenting, fordi en akseptor som allerede har akseptert en verdi, ignorerer nye Prepare-meldinger",
                "Promise({4, P3}) med verdien til P3, slik at P3 kan foreslå sin egen verdi"],
    "answer": 0,
    "why": "{4, P3} er høyere enn alle tidsstempler akseptoren har sett, så den gir et løfte, og løftet må inneholde det tidligere aksepterte forslaget (tidsstempel og verdi), her {2, P1} og x. Det tidligere løftet til {3, P2} er ikke noe som ble akseptert, og derfor er det ikke med. Akseptorer kan gi løfter og akseptere flere ganger med stigende tidsstempler, og de kjenner ikke P3 sin verdi i fase 1.",
})
Q.append({
    "points": 4, "topic": "paxos-transactions", "calc": True,
    "blocks": [
        {"t": "b", "text": "Tre forslagsstillere (proposers) kjører Basic Paxos mot tre akseptorer. Hver forslagsstiller sender Prepare med tidsstempel {1, id} på sitt starttidspunkt; tidsstempler sammenlignes først på tallet og deretter på id. Latensen fra en forslagsstiller til alle akseptorene og tilbake er den samme i begge retninger, og akseptorene svarer straks. Accept sendes i det øyeblikket løftene kommer frem. Forslagsstillere som blir ignorert, prøver ikke på nytt, og ingen feil oppstår. Hvilken verdi blir valgt (decided)?"},
        {"t": "table", "rows": [["Forslagsstiller", "id", "Starttid", "Latens hver vei", "Egen verdi"]] +
                               [[f"P{pid}", str(pid), str(start), str(lat), val] for pid, start, lat, val in PAXOS]},
    ],
    "options": ["Rød", "Blå", "Grønn", "Ingen verdi; forslagene blokkerer hverandre"],
    "answer": 2,
    "why": "P1 får løfter (Prepare ankommer 30), men P2 sin Prepare {1,2} ankommer 65, før P1 sin Accept ankommer 90, så P1 blir ignorert. P2 får løftene ved 105, og Accept(Grønn) ankommer 145 og aksepteres av alle, dvs. et kvorum. P3 sin Prepare ankommer først 150; løftene bærer ({1,2}, Grønn), så P3 må foreslå Grønn (Accept ankommer 190). Blå er fristelsen fordi P3 har høyest id, men en verdi som allerede er akseptert av et kvorum, kan ikke endres.",
})
Q.append({
    "points": 4, "topic": "paxos-transactions", "calc": True,
    "blocks": [
        {"t": "b", "text": "I fire ulike transaksjoner T1–T4 som bruker 2PC, har koordinatoren krasjet. Deltaker P har ikke fått noen beslutning fra koordinatoren, og spør de andre deltakerne i transaksjonen om tilstanden deres. Hva kan P gjøre i hver transaksjon uten å bryte atomisiteten?"},
        {"t": "table", "rows": _tpc_rows()},
    ],
    "options": ["T1: blokkere, T2: commit, T3: blokkere, T4: abort",
                "T1: abort, T2: blokkere, T3: blokkere, T4: abort",
                "T1: blokkere, T2: blokkere, T3: abort, T4: blokkere",
                "T1: abort, T2: commit, T3: abort, T4: blokkere"],
    "answer": 3,
    "why": "T1: R har ikke stemt, så koordinatoren kan ikke ha besluttet commit; abort er trygt. T2: Q er Committed, altså var beslutningen commit, uansett hva R gjør. T3: P har ikke stemt Ja, og en deltaker kan alltid avbryte ensidig før den har stemt. T4: Q er Ready og R er ukjent; R kan ha fått DoCommit eller stemt Nei, så P må blokkere til koordinatoren (eller R) svarer; å avbryte fordi R ikke svarer kan bryte atomisiteten hvis R allerede har committet.",
})

# ---- L11
Q.append({
    "points": 3, "topic": "multimedia", "calc": False,
    "blocks": [{"t": "b", "text": "En videostrøm bruker i gjennomsnitt 3 Mbit/s, men topper på 8 Mbit/s. Ressursforvalterens adgangskontroll (admission control) reserverer 8 Mbit/s for strømmen. Hvilken ressursallokeringsstrategi er dette, og hva er konsekvensen?"}],
    "options": ["Optimistisk allokering: statistisk garantert QoS og god utnyttelse av de tilgjengelige ressursene",
                "Pessimistisk allokering: deterministisk garantert QoS, men dårlig utnyttelse av ressursene",
                "Ingen reservasjon (best effort): ingen garanti, men full utnyttelse",
                "Pessimistisk allokering: statistisk garantert QoS og god utnyttelse av ressursene"],
    "answer": 1,
    "why": "Pessimistisk allokering reserverer for verste tilfelle (her toppen på 8 Mbit/s) og gir deterministisk garantert QoS, men ressursene står ofte ubrukt. Optimistisk allokering reserverer for gjennomsnittet og gir bare statistiske garantier, og best effort reserverer ingenting.",
})
Q.append({
    "points": 4, "topic": "multimedia", "calc": True,
    "blocks": [{"t": "b", "text": f"En avsender former trafikken med en token bucket som rommer {TB_SIZE} tokens og er full ved starten av tikk 1. Ved starten av hver av tikkene 2, 3, … legges {TB_RATE} nye tokens til, men bøtten rommer aldri mer enn {TB_SIZE} (overskudd kastes). I hver tikk sendes så mange ventende pakker som det finnes tokens, og hver pakke bruker ett token; linjen har ellers ubegrenset kapasitet. Rett før tikk 1 kommer en burst på {TB_BURST} pakker, og ingen flere pakker kommer etterpå. Hvor mange pakker er sendt etter de første {TB_TICKS} tikkene?"}],
    "options": ["12 pakker", "16 pakker", "18 pakker", "20 pakker"],
    "answer": 1,
    "why": "Tikk 1 sender 6 pakker og tømmer bøtten; tikkene 2–6 får 2 tokens hver og sender 2 pakker hver, så totalt 6 + 5·2 = 16. 12 = 2·6 er hva en leaky bucket med samme rate ville sendt (ingen burst), 18 = 6 + 6·2 teller påfyll også i tikk 1 selv om bøtten allerede er full, og 20 ville kreve at hele bursten slipper gjennom.",
})

# ---- L12
Q.append({
    "points": 3, "topic": "web-cloud-iot", "calc": False,
    "blocks": [{"t": "b", "text": "Et IoT-system for trafikktelling har én enkelt node med kamera. Noden sender alle bildene til skyen, der de lagres og analyseres med beregningstunge bildegjenkjenningsmodeller, og brukerne følger resultatene i en skybasert applikasjon. Hvilket IoT-designnivå (level) er dette?"}],
    "options": ["Nivå 1", "Nivå 2", "Nivå 5", "Nivå 3"],
    "answer": 3,
    "why": "Nivå 3 har én node, og både lagring og analyse skjer i skyen, med skybasert applikasjon; det passer når datamengdene er store og analysen er beregningstung. På nivå 1 skjer lagring og analyse lokalt, på nivå 2 lagres data i skyen, men analysen er lokal, og nivå 5 har mange endenoder og en koordinatornode.",
})
Q.append({
    "points": 3, "topic": "web-cloud-iot", "calc": False,
    "blocks": [
        {"t": "b", "text": "Hvilken skytjenestemodell (cloud service model) passer til hver av de tre bedriftene?"},
        {"t": "ol", "items": [["(i)", " Selgerne bruker et ferdig CRM-system gjennom nettleseren, og bedriften drifter ingen programvare selv."],
                              ["(ii)", " Utviklerne laster opp en Python-webapplikasjon og bryr seg ikke om antall prosessorer eller mengden minne."],
                              ["(iii)", " Driftsteamet leier virtuelle maskiner, velger operativsystem og installerer og patcher databasen selv."]]},
    ],
    "options": ["(i) PaaS, (ii) SaaS, (iii) IaaS",
                "(i) SaaS, (ii) PaaS, (iii) IaaS",
                "(i) SaaS, (ii) IaaS, (iii) PaaS",
                "(i) PaaS, (ii) IaaS, (iii) SaaS"],
    "answer": 1,
    "why": "SaaS er ferdige applikasjoner øverst i skystakken, brukt via nettportaler (som Salesforce CRM). PaaS gir et miljø for å utvikle og distribuere applikasjoner uten å konfigurere maskinressurser (som Google App Engine). IaaS leier ut virtualiserte ressurser der kunden selv velger OS og programvarestakk (som Amazon EC2).",
})

EXAM = {
    "id": "practice-1",
    "title": "Øvingseksamen 1",
    "kind": "Øvingseksamen laget for drillen (ikke en ekte eksamen)",
    "minutes": 240,
    "questions": Q,
}
