"""Ekstra øvingssett for IN5020: nye flervalgsoppgaver på temaene som Rutgers CS 417 tester i eksamen 2 og 3.

Ingen oppgave er kopiert eller oversatt fra kildene; de er bare brukt til å se hvilke begreper som testes.
Hver beregningsoppgave har scenarioet sitt som data nedenfor, og computed() regner ut fasiten fra dataene.
"""
from fractions import Fraction
from math import comb

# ---------------------------------------------------------------- scenario data

# Lamport clocks: per process, events in order: (name, "local") | (name, "send", msg) | (name, "recv", msg)
LAM = {"p1": [("a", "local"), ("b", "send", "m1"), ("c", "recv", "m3"), ("d", "local")],
       "p2": [("e", "recv", "m1"), ("f", "send", "m2"), ("g", "local")],
       "p3": [("h", "local"), ("i", "local"), ("j", "recv", "m2"), ("k", "send", "m3")]}
LAM_ASK = ("c", "g")

# Vector clocks: same format; which of the option pairs is concurrent?
VC = {"p1": [("a", "send", "m1"), ("b", "local"), ("c", "recv", "m3")],
      "p2": [("d", "recv", "m1"), ("e", "send", "m2"), ("f", "local")],
      "p3": [("g", "local"), ("h", "recv", "m2"), ("i", "send", "m3")]}
VC_PAIRS = [("a", "h"), ("g", "c"), ("d", "i"), ("b", "f")]

# Ricart–Agrawala: RA_HELD is in the critical section; the others request with Lamport timestamp T.
RA_N, RA_HELD = 4, "P2"
RA_REQ = {"P1": 7, "P3": 5, "P4": 7}

# Messages per critical-section entry: N processes, K entries in total.
MX_N, MX_K = 6, 4

# Bully election: ids 1..N, BULLY_DOWN have crashed (including the old coordinator), BULLY_DETECT notices it.
BULLY_N, BULLY_DOWN, BULLY_DETECT = 7, {7}, 4

# Byzantine processes (without digital signatures)
BYZ_F = 2

# Quorum configurations
QUORUM_N = 8
QUORUM_OPTS = [(5, 4), (2, 6), (3, 6), (6, 3)]

# Availability: each replica independently up with probability AV_UP
AV_N, AV_R, AV_W, AV_UP = 4, 2, 3, Fraction(9, 10)

# Pastry
PASTRY_A = "6F1C3A"
PASTRY_LEAF = ["6F1A02", "6F1B77", "6F1D10", "6F1E95"]
PASTRY_ROWS = {0: ["0A3F11", "1D2E70", "2B9C04", "3E0A55", "4C7713", "5A2B90", "8F01C2", "B3D4E0", "E0A971"],
               1: ["603B21", "64E0A7", "6A1F33", "6C9902"],
               2: ["6F0A11", "6F2C90", "6F4002", "6F5100", "6F9A40"]}
PASTRY_D = "6F4B21"

# Paxos: promises P4 received from a quorum (3 of 5 acceptors); timestamps (N, id).
PAXOS_OWN = "Rosa"
PAXOS_PROMISES = [None, ((3, 1), "Gul"), ((3, 2), "Lilla")]

# 2PC recovery: (label, role, logged state)
REC = [("A", "deltaker", "ready"), ("B", "koordinator", "ready"),
       ("C", "deltaker", "committed"), ("D", "koordinator", "committed")]
REC_ACTION = {("koordinator", "init"): "ingenting", ("deltaker", "init"): "ingenting",
              ("koordinator", "ready"): "AbortTransaction", ("deltaker", "ready"): "GetDecision",
              ("koordinator", "committed"): "DoCommit", ("deltaker", "committed"): "HaveCommitted",
              ("koordinator", "performed"): "ingenting"}


# ---------------------------------------------------------------- calculations

def _run(procs, kind):
    """Lamport ("lam") or vector ("vc") clocks for events given as ordered lists per process."""
    names = sorted(procs)
    idx = {p: i for i, p in enumerate(names)}
    pos = {p: 0 for p in names}
    local = {p: ([0] * len(names) if kind == "vc" else 0) for p in names}
    sent, clock = {}, {}
    total = sum(len(v) for v in procs.values())
    while len(clock) < total:
        progressed = False
        for p in names:
            while pos[p] < len(procs[p]):
                ev = procs[p][pos[p]]
                if ev[1] == "recv" and ev[2] not in sent: break
                if kind == "vc":
                    v = local[p][:]
                    if ev[1] == "recv": v = [max(x, y) for x, y in zip(v, sent[ev[2]])]
                    v[idx[p]] += 1
                else:
                    v = (max(local[p], sent[ev[2]]) if ev[1] == "recv" else local[p]) + 1
                if ev[1] == "send": sent[ev[2]] = v
                clock[ev[0]] = local[p] = v
                pos[p] += 1
                progressed = True
        assert progressed, "deadlock in event data"
    return clock


def _concurrent(va, vb):
    le = all(x <= y for x, y in zip(va, vb))
    ge = all(x >= y for x, y in zip(va, vb))
    return not le and not ge


def _ra_order():
    return [p for p, _ in sorted(RA_REQ.items(), key=lambda kv: (kv[1], int(kv[0][1:])))]


def _bully():
    live = [i for i in range(1, BULLY_N + 1) if i not in BULLY_DOWN]
    initiators = [BULLY_DETECT] + [i for i in live if i > BULLY_DETECT]
    elections = sum(BULLY_N - i for i in initiators)              # to every higher id, crashed or not
    answers = sum(len([j for j in live if j > i]) for i in initiators)
    winner = max(live)
    coordinator = winner - 1                                     # to every lower id
    return elections + answers + coordinator


def _quorum_ok(r, w): return r + w > QUORUM_N and 2 * w > QUORUM_N


def _at_least(k, n, p): return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def _dec(x): return f"{float(x):.4f}".replace(".", ",")


def _pastry_next():
    d, a = int(PASTRY_D, 16), int(PASTRY_A, 16)
    leaf = [int(x, 16) for x in PASTRY_LEAF]
    if min(leaf) <= d <= max(leaf):
        return min(PASTRY_LEAF + [PASTRY_A], key=lambda g: abs(int(g, 16) - d))
    p = next(k for k in range(6) if PASTRY_D[k] != PASTRY_A[k])
    hits = [g for g in PASTRY_ROWS[p] if g[:p] == PASTRY_A[:p] and g[p] == PASTRY_D[p]]
    assert len(hits) == 1
    return hits[0]


def _paxos_value():
    prev = [pr for pr in PAXOS_PROMISES if pr is not None]
    return max(prev)[1] if prev else PAXOS_OWN


def _match(key, text_or_pred):
    qno = next(i for i, q in enumerate(EXAM["questions"], 1) if q.get("key") == key)
    opts = EXAM["questions"][qno - 1]["options"]
    pred = text_or_pred if callable(text_or_pred) else (lambda o: o == text_or_pred)
    hits = [i for i, o in enumerate(opts) if pred(o)]
    assert len(hits) == 1, (key, qno, hits)
    return qno, hits[0]


def computed():
    out = []
    lam = _run(LAM, "lam")
    out.append(_match("lamport", f"L({LAM_ASK[0]}) = {lam[LAM_ASK[0]]}, L({LAM_ASK[1]}) = {lam[LAM_ASK[1]]}"))
    vc = _run(VC, "vc")
    conc = [f"{a} og {b}" for a, b in VC_PAIRS if _concurrent(vc[a], vc[b])]
    assert len(conc) == 1
    out.append(_match("vc", conc[0]))
    out.append(_match("ra", ", ".join(_ra_order())))
    out.append(_match("mx", f"Sentral tjener: {3 * MX_K}, Ricart–Agrawala: {2 * (MX_N - 1) * MX_K}"))
    out.append(_match("bully", f"{_bully()} meldinger"))
    n = next(n for n in range(1, 100) if 3 * BYZ_F < n)
    out.append(_match("byz", f"N = {n}"))
    good = [(r, w) for r, w in QUORUM_OPTS if _quorum_ok(r, w)]
    assert len(good) == 1
    out.append(_match("quorum", f"N_R = {good[0][0]}, N_W = {good[0][1]}"))
    out.append(_match("avail", f"lesing {_dec(_at_least(AV_R, AV_N, AV_UP))}, skriving {_dec(_at_least(AV_W, AV_N, AV_UP))}"))
    out.append(_match("pastry", lambda o: o.startswith(_pastry_next())))
    out.append(_match("paxos", _paxos_value()))
    out.append(_match("rec", ", ".join(f"{lab}: {REC_ACTION[(role, st)]}" for lab, role, st in REC)))
    return dict(out)


def scenes():
    return {}


# ---------------------------------------------------------------- table builders

def _ev_text(procs, p, ev):
    if ev[1] == "local": return f"{ev[0]}: lokal hendelse"
    if ev[1] == "recv": return f"{ev[0]}: mottar {ev[2]}"
    dest = next(q for q, evs in procs.items() for e in evs if e[1] == "recv" and e[2] == ev[2])
    return f"{ev[0]}: sender {ev[2]} til {dest}"


def _ev_rows(procs):
    return [["Prosess", "Hendelser i rekkefølge"]] + \
           [[p, " → ".join(_ev_text(procs, p, ev) for ev in procs[p])] for p in sorted(procs)]


def _pastry_rows():
    return [[f"Tabell hos A = {PASTRY_A}", "Noder (GUID)"],
            ["Leaf set (l = 2)", ", ".join(PASTRY_LEAF)],
            ["Rad 0 (deler ingen sifre med A)", ", ".join(PASTRY_ROWS[0])],
            [f"Rad 1 (deler prefikset {PASTRY_A[:1]})", ", ".join(PASTRY_ROWS[1])],
            [f"Rad 2 (deler prefikset {PASTRY_A[:2]})", ", ".join(PASTRY_ROWS[2])]]


def _ts(t): return "{" + f"{t[0]}, P{t[1]}" + "}"


def _paxos_rows():
    rows = [["Akseptor", "Promise({4, P4}) inneholder"]]
    for i, pr in enumerate(PAXOS_PROMISES, 1):
        rows.append([f"A{i}", "ingen tidligere akseptert verdi (null)" if pr is None
                     else f"tidligere akseptert: tidsstempel {_ts(pr[0])}, verdi {pr[1]}"])
    return rows


REC_STATE = {("deltaker", "ready"): "Ready: har stemt Ja på CanCommit?, ingen beslutning mottatt",
             ("koordinator", "ready"): "Ready: har sendt CanCommit? og venter på svar, ingen beslutning logget",
             ("deltaker", "committed"): "Committed: har utført DoCommit",
             ("koordinator", "committed"): "Committed: beslutningen commit er logget"}


def _rec_rows():
    return [["Prosess", "Rolle", "Siste tilstand i loggen"]] + \
           [[lab, role, REC_STATE[(role, st)]] for lab, role, st in REC]


Q = []

# ---- L01 / L02
Q.append({
    "points": 3, "topic": "intro", "calc": False,
    "blocks": [{"t": "b", "text": "En app slår opp en kunde med 1500 små, sekvensielle fjernkall, ett per felt, og hvert svar er bare noen titalls byte. På utviklernes lokalnett tar oppslaget under et halvt sekund. Når tjeneren flyttes til et datasenter på et annet kontinent, tar det samme oppslaget flere minutter, selv om ingen meldinger går tapt og linjen er langt fra full. Hvilken feilaktig antakelse (fallacy) om distribuerte systemer har utviklerne gjort?"}],
    "options": ["Nettverket er pålitelig (the network is reliable)",
                "Båndbredden er uendelig (bandwidth is infinite)",
                "Latensen er null (latency is zero)",
                "Topologien endrer seg ikke (topology doesn't change)"],
    "answer": 2,
    "why": "Hvert av de 1500 kallene koster en full rundtur, og over et kontinent blir det mange millisekunder per kall, altså minutter totalt. Det er latensen som dreper ytelsen, ikke båndbredden, for svarene er små og linjen er ikke full. Ingen meldinger går tapt, så pålitelighet er ikke problemet, og topologien er ikke det som endrer seg underveis.",
})
Q.append({
    "points": 3, "topic": "system-models", "calc": False,
    "blocks": [{"t": "b", "text": "En replika har en programvarefeil. Når to klienter spør om den samme verdien samtidig, svarer den 17 til den ene og 42 til den andre. Ellers svarer den raskt og innenfor alle tidsgrenser. Hvilken feilklasse i feilmodellen (failure model) er dette?"}],
    "options": ["Krasjfeil (crash / fail-stop)",
                "Utelatelsesfeil (omission failure) i send-retningen",
                "Tidsfeil (timing / performance failure)",
                "Vilkårlig feil (arbitrary / Byzantine failure)"],
    "answer": 3,
    "why": "En prosess som sender feil eller motstridende verdier, har en vilkårlig (bysantinsk) feil: den kan sende vilkårlige meldinger. Ved krasj og utelatelse sender prosessen ingenting (eller mister meldinger), og tidsfeil handler om at svar kommer for sent. Her kommer svarene i tide, men innholdet er galt.",
})

# ---- L03
Q.append({
    "points": 3, "topic": "object-based", "calc": False,
    "blocks": [{"t": "b", "text": "En CORBA-klient sender en struct Person {navn: string, alder: long} marshallert i CDR, og en Java-klient sender et Person-objekt med Java-serialisering. Hvilken påstand om de to eksterne datarepresentasjonene (external data representation) er riktig?"}],
    "options": ["I CDR sendes bare verdiene, fordi typene er kjent fra IDL-grensesnittet hos begge parter; Java-serialisering tar med informasjon om klassen (navn og versjonsnummer) i den serialiserte formen",
                "I CDR må avsenderen alltid konvertere til big-endian før sending, mens Java-serialisering bruker avsenderens egen byte-rekkefølge",
                "Begge formatene er tekstbaserte og selvbeskrivende, på samme måte som XML",
                "Java-serialisering sender bare verdiene, mens CDR tar med det fulle typenavnet foran hvert felt"],
    "answer": 0,
    "why": "CDR forutsetter at avsender og mottaker kjenner typene og rekkefølgen fra IDL, så bare verdiene sendes. Java-serialisering legger inn klassenavn og versjonsnummer slik at mottakeren kan rekonstruere objektet. CDR lar avsenderen bruke sin egen byte-rekkefølge og merker meldingen med den (det er Java som har fast big-endian), og begge formatene er binære.",
})
Q.append({
    "points": 3, "topic": "object-based", "calc": False,
    "blocks": [{"t": "b", "text": "En RPC-tjeneste har at-least-once-semantikk (at-least-once call semantics): klienten sender forespørselen på nytt til den får svar, og tjeneren filtrerer ikke bort duplikater. Hvilken operasjon kan trygt brukes, fordi resultatet blir det samme om den utføres flere ganger?"}],
    "options": ["settInn(konto, 200): legg 200 kr til saldoen",
                "settMåltemperatur(rom 4, 21 °C)",
                "skrivLoggLinje(\"dør åpnet\"): legg til en linje sist i loggen",
                "nesteKønummer(): øk telleren og returner den nye verdien"],
    "answer": 1,
    "why": "Under at-least-once kan en operasjon bli utført flere ganger, så bare idempotente operasjoner er trygge. Å sette måltemperaturen til 21 °C gir samme tilstand uansett hvor mange ganger det gjøres. De tre andre endrer tilstanden for hver utførelse: saldoen vokser, loggen får flere linjer og telleren øker.",
})
Q.append({
    "points": 3, "topic": "object-based", "calc": False,
    "blocks": [{"t": "b", "text": "I et RMI-system teller tjeneren referansene til fjernobjektet B, og klientene sender addRef(B) og removeRef(B). En laptop som holder en referanse til B, forsvinner for godt fra nettet uten å sende removeRef(B). Tjeneren går derfor over til leiekontrakter (leases): en klient får beholde referansen i en begrenset tid og må fornye den. Hva oppnår man?"}],
    "options": ["B blir slettet straks laptopen forsvinner, fordi tjeneren oppdager krasjet umiddelbart",
                "Klientene trenger ikke lenger sende noen meldinger til tjeneren for å holde referansen i live",
                "Når en klient ikke fornyer leiekontrakten før den utløper, regner tjeneren referansen som borte, så en forsvunnet klient ikke holder B i live for alltid",
                "Leiekontrakter garanterer at B aldri slettes så lenge en klient kan komme til å trenge det, også etter lang frakobling"],
    "answer": 2,
    "why": "Ren referansetelling avhenger av at removeRef faktisk kommer frem, så en klient som krasjer eller forsvinner, holder objektet i live for alltid. Med leiekontrakter utløper referansen av seg selv hvis den ikke fornyes. Tjeneren oppdager ikke krasjet umiddelbart, klientene må sende fornyelser, og en klient som har vært borte lenger enn leietiden, kan ha mistet objektet.",
})

# ---- L04
Q.append({
    "points": 3, "topic": "components-web", "calc": False,
    "blocks": [{"t": "b", "text": "En ordretjeneste er i dag en SOAP-tjeneste beskrevet i WSDL: operasjonene getOrder(ordreId) og cancelOrder(ordreId) sendes som XML-konvolutter med POST til ett endepunkt, /OrderService. Tjenesten skal skrives om til REST. Hvilket design følger REST-prinsippene?"}],
    "options": ["Hver ordre blir en ressurs med egen URI, for eksempel /orders/17, og operasjonene uttrykkes med HTTP-metodenes enhetlige grensesnitt: GET /orders/17 for å lese og DELETE /orders/17 for å kansellere",
                "Operasjonene beholdes som egne endepunkter, POST /orders/getOrder og POST /orders/cancelOrder, men XML byttes ut med JSON",
                "Tjenesten beskrives fortsatt i WSDL, og hvert kall pakkes i en SOAP-konvolutt, men sendes med HTTP GET",
                "Tjeneren lagrer klientens sesjonstilstand mellom kallene, slik at klienten slipper å oppgi ordre-ID i hvert kall"],
    "answer": 0,
    "why": "REST er ressursorientert: data identifiseres med URI-er, og operasjonene er de faste HTTP-metodene (GET, PUT, POST, DELETE) på ressursene. Handlinger i URL-en (getOrder, cancelOrder) er fortsatt RPC-stil uansett dataformat, og SOAP/WSDL er nettopp stilen man går bort fra. REST er dessuten tilstandsløst, så tjeneren skal ikke holde sesjonstilstand mellom kallene.",
})

# ---- L05: time
Q.append({
    "points": 3, "topic": "time-coordination", "calc": False,
    "blocks": [{"t": "b", "text": "For to hendelser a og b i en kjøring gjelder L(a) < L(b) for Lamport-tidsstemplene. Hva kan vi konkludere med sikkerhet?"}],
    "options": ["a → b (a skjedde før b)",
                "a og b er samtidige (a ∥ b)",
                "b → a er umulig, men vi kan ikke avgjøre om a → b eller a ∥ b",
                "a og b må ha skjedd i samme prosess"],
    "answer": 2,
    "why": "Lamport-klokker oppfyller bare at a → b gir L(a) < L(b). Hvis b → a, ville L(b) < L(a), så det er utelukket. Det omvendte gjelder ikke: L(a) < L(b) kan like gjerne komme av to samtidige hendelser. For å avgjøre samtidighet trengs vektorklokker.",
})
Q.append({
    "key": "lamport", "points": 4, "topic": "time-coordination", "calc": True,
    "blocks": [
        {"t": "b", "text": f"Tre prosesser bruker Lamport-klokker. Alle klokker starter på 0. Før hver hendelse (også sending og mottak) øker prosessen klokken med 1, og ved mottak settes klokken først til maksimum av egen verdi og tidsstempelet i meldingen. Tabellen viser hendelsene i hver prosess i rekkefølge. Hva er L({LAM_ASK[0]}) og L({LAM_ASK[1]})?"},
        {"t": "table", "rows": _ev_rows(LAM)},
    ],
    "options": ["L(c) = 3, L(g) = 3", "L(c) = 7, L(g) = 5", "L(c) = 6, L(g) = 5", "L(c) = 8, L(g) = 5"],
    "answer": 1,
    "why": "p1: a = 1, b = 2. p3: h = 1, i = 2. p2: e = max(0, 2) + 1 = 3, f = 4, g = 5. p3: j = max(2, 4) + 1 = 5, k = 6. p1: c = max(2, 6) + 1 = 7 (og d = 8). Svaret 3/3 teller bare lokale hendelser, 6 glemmer å legge til 1 etter maksimum, og 8 er L(d).",
})
Q.append({
    "key": "vc", "points": 4, "topic": "time-coordination", "calc": True,
    "blocks": [
        {"t": "b", "text": "Tre prosesser p1, p2 og p3 bruker vektorklokker (vector clocks), der komponent i hører til pi. Tabellen viser hendelsene i hver prosess i rekkefølge. Hvilket par av hendelser er samtidige (concurrent, a ∥ b)?"},
        {"t": "table", "rows": _ev_rows(VC)},
    ],
    "options": ["a og h", "g og c", "d og i", "b og f"],
    "answer": 3,
    "why": "Vektorklokkene blir a = (1,0,0), b = (2,0,0), c = (3,2,3), d = (1,1,0), e = (1,2,0), f = (1,3,0), g = (0,0,1), h = (1,2,2), i = (1,2,3). b = (2,0,0) og f = (1,3,0) er usammenlignbare, altså samtidige. De andre parene er kausalt ordnet: a → d → e → h, g → h → i → c og d → e → h → i, selv om g og c ligger på ulike prosesser og ikke har noen direkte melding mellom seg.",
})
Q.append({
    "points": 3, "topic": "time-coordination", "calc": False,
    "blocks": [{"t": "b", "text": "Seks prosesser bruker den ringbaserte algoritmen for gjensidig utelukkelse (ring-based mutual exclusion). Hvilken påstand stemmer med evalueringen av algoritmen i forelesningen?"}],
    "options": ["Tokenet sendes videre rundt ringen og bruker meldinger også når ingen prosess vil inn i den kritiske regionen",
                "Inngangen til den kritiske regionen følger happened-before-relasjonen uten noen ekstra mekanisme",
                "Algoritmen har en sentral flaskehals, fordi alle forespørsler går via prosessen som startet ringen",
                "Et krasj i en prosess som ikke holder tokenet, er ufarlig, fordi tokenet bare hopper over den"],
    "answer": 0,
    "why": "Forelesningen nevner at ringalgoritmen sender overflødige meldinger når ingen vil inn, og at en prosess kan måtte vente lenge på tokenet. Den har ingen sentral flaskehals. Sikkerhet og liveness er oppfylt uten feil, men ordning krever en ekstra mekanisme, og et krasj er problematisk: ringen må repareres og det må finnes nøyaktig ett token.",
})
Q.append({
    "key": "ra", "points": 4, "topic": "time-coordination", "calc": True,
    "blocks": [
        {"t": "b", "text": f"{RA_N} prosesser P1–P{RA_N} bruker Ricart–Agrawala-algoritmen. {RA_HELD} er i den kritiske regionen (HELD) og vil ikke inn igjen etterpå. Mens {RA_HELD} er der, sender de tre andre forespørsler med tidsstemplene i tabellen, og alle forespørslene kommer frem til alle før {RA_HELD} går ut. Tidsstempler sammenlignes som par ⟨T, prosess-id⟩, med lavest id først ved lik T. I hvilken rekkefølge går de tre prosessene inn i den kritiske regionen?"},
        {"t": "table", "rows": [["Prosess", "Forespørselens tidsstempel T"]] + [[p, str(t)] for p, t in sorted(RA_REQ.items())]},
    ],
    "options": ["P1, P3, P4", "P1, P4, P3", "P3, P1, P4", "P3, P4, P1"],
    "answer": 2,
    "why": "En prosess i WANTED svarer straks bare på forespørsler med lavere ⟨T, id⟩ enn sin egen, og køer resten; P2 køer alle til den går ut. P3 ⟨5, 3⟩ får svar fra P1 og P4 straks og fra P2 ved utgang, så den går først. P1 ⟨7, 1⟩ har lavere par enn P4 ⟨7, 4⟩, så P4 svarer P1, og P1 går inn når P3 er ferdig. P4 må vente på svar fra P1. Rekkefølgen sortert på prosess-id eller med motsatt regel for like T er feil.",
})
Q.append({
    "key": "mx", "points": 4, "topic": "time-coordination", "calc": True,
    "blocks": [{"t": "b", "text": f"{MX_N} prosesser deler en kritisk region, og til sammen skjer {MX_K} innganger (fire ulike prosesser går inn én gang hver). Sammenlign to algoritmer. (1) Sentral tjener: tjeneren er en egen prosess utenom de {MX_N}, og hver inngang koster en forespørsel (request), en tillatelse (grant) og en frigivelse (release). (2) Ricart–Agrawala uten støtte for multicast i nettet, der hver forespørsel sendes som egne meldinger. Hvor mange meldinger sendes totalt for de {MX_K} inngangene?"}],
    "options": ["Sentral tjener: 8, Ricart–Agrawala: 40", "Sentral tjener: 12, Ricart–Agrawala: 40",
                "Sentral tjener: 12, Ricart–Agrawala: 24", "Sentral tjener: 12, Ricart–Agrawala: 48"],
    "answer": 1,
    "why": "Sentral tjener: 3 meldinger per inngang, 3 · 4 = 12. Ricart–Agrawala: forespørsel til de n − 1 andre og n − 1 svar, altså 2(n − 1) = 10 per inngang og 40 totalt. 8 glemmer release-meldingen, 24 = n per inngang gjelder bare med multicast i nettet, og 48 regner 2n per inngang.",
})
Q.append({
    "key": "bully", "points": 4, "topic": "time-coordination", "calc": True,
    "blocks": [{"t": "b", "text": f"Prosessene har id 1–{BULLY_N}, og koordinatoren {max(BULLY_DOWN)} har krasjet; alle andre lever. Prosess {BULLY_DETECT} oppdager krasjet og starter et valg med bully-algoritmen fra forelesningen. Regn slik: en prosess som starter valg, sender election til alle med høyere id (også til den krasjede); hver levende prosess som får en election-melding, svarer med answer og starter sitt eget valg hvis den ikke allerede har gjort det (hver starter høyst én gang); vinneren sender coordinator til alle med lavere id. Ingen tidsavbrudd fører til nye valg. Hvor mange meldinger sendes totalt?"}],
    "options": ["10 meldinger", "14 meldinger", "17 meldinger", "20 meldinger"],
    "answer": 1,
    "why": "Valg startes av 4, 5 og 6. Election: 4 → 5, 6, 7 (3), 5 → 6, 7 (2), 6 → 7 (1), til sammen 6. Answer: 5 og 6 svarer 4, 6 svarer 5, til sammen 3 (7 svarer ikke). Prosess 6 får ikke svar og sender coordinator til 1–5 (5). Totalt 6 + 3 + 5 = 14. 10 får man hvis bare 4 sender election-meldinger, og det bryter regelen om at mottakerne starter egne valg.",
})
Q.append({
    "points": 3, "topic": "time-coordination", "calc": False,
    "blocks": [{"t": "b", "text": "Prosessene i en ring har id-ene 8, 15, 4, 23, 11 og 19, og meldinger går i denne rekkefølgen (19 sender videre til 8). Prosess 4 starter et valg med den ringbaserte valgalgoritmen fra forelesningen, og ingen andre starter valg. Hvilken påstand stemmer?"}],
    "options": ["Prosess 23 sender ⟨El. 4⟩ videre uendret, fordi det ikke var den som startet valget",
                "Prosess 4 blir koordinator når ⟨El. 4⟩ har gått en hel runde og kommer tilbake til den",
                "Prosess 19 erstatter ⟨El. 23⟩ med ⟨El. 19⟩, fordi den ligger nærmere initiativtakeren i ringen",
                "Prosess 11 sender ⟨El. 23⟩ videre, og når ⟨El. 23⟩ kommer tilbake til 23, vet 23 at den er valgt og sender ⟨C. 23⟩ rundt ringen"],
    "answer": 3,
    "why": "En prosess som mottar en election-melding med lavere id enn sin egen, erstatter id-en med sin egen; er id-en høyere, sender den meldingen uendret videre. 23 bytter derfor ⟨El. 4⟩ ut med ⟨El. 23⟩, og 11, 19, 8, 15 og 4 sender den videre. Når meldingen har gått en runde uten å bli endret, vet 23 at den har høyest id og kunngjør seg med ⟨C. 23⟩.",
})
Q.append({
    "key": "byz", "points": 3, "topic": "time-coordination", "calc": True,
    "blocks": [{"t": "b", "text": f"Ifølge forelesningen er konsensus umulig når minst en tredjedel av alle prosessene er ondsinnede (malicious / bysantinske), hvis man ikke bruker digitale signaturer. Et system uten signaturer skal tåle f = {BYZ_F} slike prosesser. Hva er det minste antallet prosesser N som holder systemet under denne grensen?"}],
    "options": ["N = 5", "N = 6", "N = 7", "N = 9"],
    "answer": 2,
    "why": "Grensen er nådd når f ≥ N/3, så vi trenger N > 3f = 6, altså N = 3f + 1 = 7. Med N = 6 er 2 nøyaktig en tredjedel, og det er nok til at konsensus er umulig. N = 5 er en enkel flertallsgrense (2f + 1), som holder for krasjfeil, men ikke for ondsinnede prosesser.",
})
Q.append({
    "points": 3, "topic": "time-coordination", "calc": False,
    "blocks": [{"t": "b", "text": "Forelesningen sier at konsensus er umulig å løse i asynkrone systemer der prosesser kan feile, men at resultatet kan omgås. Hvilken av disse er IKKE en av måtene forelesningen nevner for å omgå nettopp dette resultatet?"}],
    "options": ["Å signere alle meldinger med digitale signaturer",
                "Å maskere feil (masking faults)",
                "Å bruke randomisering",
                "Å erklære prosessen som gjør systemet asynkront (for eksempel en treg prosess) som feilet"],
    "answer": 0,
    "why": "For asynkrone systemer med feilende prosesser nevner forelesningen maskering av feil, å erklære prosessen som skaper asynkroniteten som feilet, og randomisering. Digitale signaturer står også på lysarket, men som botemiddel for et annet resultat: at konsensus er umulig når minst en tredjedel av prosessene er ondsinnede. Signaturer gjør ikke et asynkront system synkront.",
})

# ---- L06: replication
Q.append({
    "points": 3, "topic": "replication", "calc": False,
    "blocks": [{"t": "b", "text": "En gruppe består av P1, P2, P3 og P4. P1 multicaster m1 og deretter m2. P2 multicaster m3, uavhengig av P1 sine meldinger. Alle fire prosessene leverer de tre meldingene i rekkefølgen m2, m3, m1. Hvilke ordningsgarantier er oppfylt?"}],
    "options": ["FIFO og total", "Bare total", "Kausal og total", "Bare FIFO"],
    "answer": 1,
    "why": "Alle prosessene leverer i samme rekkefølge, så totalordningen holder. FIFO er brutt, fordi m1 og m2 kommer fra samme avsender og m2 leveres før m1. Kausal ordning er da også brutt, fordi m1 → m2 (sendt i den rekkefølgen av P1), og kausal ordning omfatter FIFO. Total ordning sier ingenting om avsender eller årsak, bare at alle leverer i samme rekkefølge.",
})
Q.append({
    "points": 3, "topic": "replication", "calc": False,
    "blocks": [{"t": "b", "text": "En gruppe bruker view-synkron gruppekommunikasjon. I view v1 = {p, q, r, s} multicaster s meldingen m og forlater så gruppen. p leverer m i v1 og installerer deretter v2 = {p, q, r}. q installerer v2 først og leverer m etterpå, altså i v2. Hvordan vurderes dette?"}],
    "options": ["Det bryter view synchrony: hvis to prosesser leverer samme melding, må de levere den i samme view",
                "Det er tillatt, så lenge q til slutt leverer m",
                "Det er tillatt, fordi s ikke er med i v2, så meldinger fra s kan leveres i hvilket som helst view",
                "Det bryter bare total ordning, ikke view synchrony"],
    "answer": 0,
    "why": "View synchrony krever at prosessene leverer views og meldinger i samme sekvens: leverer to prosesser m, må de gjøre det i samme view. Her leverer p m i v1 og q i v2. At q leverer m til slutt, er ikke nok, og at avsenderen har forlatt gruppen, endrer ikke kravet. Problemet er synkroniseringen mellom view-endringer og levering, ikke rekkefølgen mellom ulike meldinger.",
})
Q.append({
    "points": 3, "topic": "replication", "calc": False,
    "blocks": [{"t": "b", "text": "En tjeneste skal replikeres på tre maskiner. Operasjonene bruker den lokale klokken og tilfeldige tall, og man vil ikke at alle replikaene skal bruke CPU på hver forespørsel. Litt lengre gjenoppretting etter en feil er akseptabelt. Hvilken replikeringsform passer best?"}],
    "options": ["Aktiv replikering, fordi alle replikaene da kan svare på spørringer med oppdaterte data",
                "Aktiv replikering, fordi den ikke krever deterministiske operasjoner",
                "Ingen replikering er mulig, fordi ikke-deterministiske operasjoner ikke kan replikeres",
                "Passiv replikering (primary-backup), fordi bare primærreplikaen utfører operasjonene og de derfor ikke trenger å være deterministiske"],
    "answer": 3,
    "why": "Aktiv replikering lar alle replikaene utføre de samme oppdateringene i samme rekkefølge, og det krever deterministiske operasjoner og koster ressurser på alle replikaene. Passiv replikering kan implementeres uten determinisme, fordi primæren utfører operasjonen og sender resultattilstanden videre; prisen er lengre gjenoppretting. Ikke-determinisme gjør altså ikke replikering umulig.",
})
Q.append({
    "key": "quorum", "points": 4, "topic": "replication", "calc": True,
    "blocks": [{"t": "b", "text": f"Et dataelement er replikert på N = {QUORUM_N} servere med kvorumbasert replikering. Hver lesing går til N_R replikaer og hver skriving til N_W replikaer. Hvilken konfigurasjon sikrer både at hvert lesekvorum overlapper hvert skrivekvorum, og at to skrivekvorum alltid overlapper hverandre?"}],
    "options": [f"N_R = {r}, N_W = {w}" for r, w in QUORUM_OPTS],
    "answer": 2,
    "why": "Kravene er N_R + N_W > N og 2·N_W > N, altså N_R + N_W > 8 og N_W > 4. (3, 6): 9 > 8 og 6 > 4, gyldig. (5, 4): lese/skrive-overlappen holder, men to skrivekvorum på 4 av 8 kan være disjunkte. (2, 6): 2 + 6 = 8 er ikke større enn N. (6, 3): skrivekvorumene overlapper ikke.",
})
Q.append({
    "key": "avail", "points": 4, "topic": "replication", "calc": True,
    "blocks": [{"t": "b", "text": f"Et dataelement er replikert på N = {AV_N} servere med kvorumbasert replikering, med lesekvorum N_R = {AV_R} og skrivekvorum N_W = {AV_W} (vilkårlige replikaer). Hver server er oppe med sannsynlighet {str(float(AV_UP)).replace('.', ',')}, uavhengig av de andre. Hva er sannsynligheten for at en lesing og en skriving kan gjennomføres (at nok servere er oppe)?"}],
    "options": ["lesing 0,9963, skriving 0,9477", "lesing 0,9999, skriving 0,6561",
                "lesing 0,9477, skriving 0,9963", "lesing 0,8100, skriving 0,7290"],
    "answer": 0,
    "why": "Lesing krever minst 2 av 4 oppe: 1 − 0,1⁴ − 4·0,9·0,1³ = 1 − 0,0001 − 0,0036 = 0,9963. Skriving krever minst 3 av 4: 0,9⁴ + 4·0,9³·0,1 = 0,6561 + 0,2916 = 0,9477. 0,9999/0,6561 er les-én/skriv-alle, og 0,81/0,729 er sannsynligheten for at bestemte 2 eller 3 servere er oppe.",
})

# ---- L08
Q.append({
    "points": 3, "topic": "comm-paradigms", "calc": False,
    "blocks": [{"t": "b", "text": "En arkitekt sammenligner meldingsorientert mellomvare (MOM) med publish/subscribe ut fra sammendragstabellen i forelesningen. Hvilken påstand stemmer?"}],
    "options": ["MOM gir full romfrikobling (space decoupling) gjennom innholdsbasert adressering, mens pub/sub bare gir delvis",
                "Pub/sub gir alltid tidsfrikobling (time decoupling), mens MOM aldri gjør det",
                "Både MOM og pub/sub adresserer mottakeren med IP-adresse, som raw sockets",
                "MOM gir delvis romfrikobling (logiske kønavn) og tidsfrikobling; pub/sub gir full romfrikobling, mens tidsfrikobling bare er mulig (hvis tjenesten er persistent)"],
    "answer": 3,
    "why": "I tabellen har MOM delvis romfrikobling (avsenderen må kjenne kønavnet), og den er persistent med tidsfrikobling. Pub/sub adresserer gjennom innhold og gir full romfrikobling, mens persistens og tidsfrikobling er mulig, men ikke gitt. Det er altså omvendt av det første alternativet, og IP-adressering hører til raw sockets.",
})
Q.append({
    "points": 3, "topic": "comm-paradigms", "calc": False,
    "blocks": [{"t": "b", "text": "En pub/sub-tjeneste for strømpriser publiserer hendelser med attributtene område, pris (øre/kWh) og tidspunkt. En abonnent vil bare ha hendelser for område NO1 med pris over 150. Hvilken abonnementsform trengs for å uttrykke dette direkte i tjenesten?"}],
    "options": ["Emnebasert (topic-based) med jokertegn, for eksempel subscribe(\"strøm.NO1.*\")",
                "Innholdsbasert (content-based): abonnementet er et område (en kuboide) i hendelsesrommet, med en intervallbetingelse på pris",
                "Typebasert (type-based), fordi alle hendelsene har de samme feltene",
                "Det kan ikke uttrykkes i pub/sub; abonnenten må hente alle hendelsene fra en meldingskø og filtrere selv"],
    "answer": 1,
    "why": "Innholdsbasert pub/sub ser en hendelse som et punkt i et flerdimensjonalt rom av attributtverdier, og et abonnement som en kuboide som kan ha intervallbetingelser, som pris > 150. Et emne med jokertegn kan velge område, men ikke uttrykke en betingelse på en verdi. Typebasert pub/sub er en generalisering av emnehierarkier og filtrerer heller ikke på verdier.",
})

# ---- L09
Q.append({
    "points": 3, "topic": "p2p", "calc": False,
    "blocks": [{"t": "b", "text": "I Pastry sendes en melding til en GUID D som ingen aktiv node har. Hva skjer med meldingen?"}],
    "options": ["Den floodes til alle naboer helt til en node som har objektet, svarer, som i Gnutella",
                "Den sendes til en sentral indeksserver som slår opp hvilken node som er ansvarlig",
                "Den leveres til den aktive noden med numerisk nærmest GUID, etter O(log N) steg",
                "Den forkastes, og avsenderen får beskjed om at GUID-en ikke finnes"],
    "answer": 2,
    "why": "Pastry leverer en melding til noden med GUID D hvis den er aktiv, og ellers til den aktive noden med numerisk nærmest GUID, i O(log N) steg. Pastry er en strukturert overlay uten sentral indeks (det er Napster), og den bruker ikke flooding som ustrukturerte nett som Gnutella.",
})
Q.append({
    "key": "pastry", "points": 4, "topic": "p2p", "calc": True,
    "blocks": [
        {"t": "b", "text": f"Node A har GUID {PASTRY_A} (heksadesimalt, forkortet) og mottar en melding adressert til D = {PASTRY_D}. Tabellen viser A sitt leaf set og de relevante radene i rutingtabellen. Hvilken node videresender A meldingen til, etter Pastrys rutingalgoritme?"},
        {"t": "table", "rows": _pastry_rows()},
    ],
    "options": ["6F4002, fordi den står i rad 2, kolonne 4",
                "6F5100, fordi den er den numerisk nærmeste av nodene A kjenner",
                "6F1E95, fordi den er det største elementet i leaf set",
                "A leverer meldingen selv, fordi ingen node A kjenner, deler prefikset 6F4B"],
    "answer": 0,
    "why": "Leaf set dekker 6F1A02–6F1E95, og D = 6F4B21 ligger utenfor, så A bruker rutingtabellen. Felles prefiks med A er 6F (p = 2), og neste siffer i D er 4, så meldingen går til R[2][4] = 6F4002, som deler prefikset 6F4 med D. 6F5100 er numerisk nærmere D (0x5DF mot 0xB1F), men numerisk avstand brukes bare når R[p][i] er tom.",
})

# ---- L10
Q.append({
    "points": 3, "topic": "paxos-transactions", "calc": False,
    "blocks": [{"t": "b", "text": "En akseptor i Basic Paxos har gitt løfte (promise) til tidsstempel {5, P2}, og det er det høyeste tidsstempelet den har sett. Deretter mottar den først Accept(v, {4, P1}) og så Accept(u, {5, P2}). Hva gjør akseptoren?"}],
    "options": ["Aksepterer begge, fordi en akseptor kan akseptere flere forslag",
                "Ignorerer begge, fordi den bare kan akseptere forslag med høyere tidsstempel enn det den har lovet",
                "Aksepterer {4, P1} fordi den kom først, og ignorerer {5, P2}",
                "Ignorerer Accept med {4, P1}, men aksepterer Accept med {5, P2}"],
    "answer": 3,
    "why": "En akseptor aksepterer en Accept med tidsstempel T hvis og bare hvis den ikke har lovet noe til en Prepare med tidsstempel høyere enn T. {4, P1} er lavere enn løftet {5, P2} og ignoreres. {5, P2} er ikke høyere enn løftet, men lik, så den aksepteres; det er nettopp forslaget løftet ble gitt til.",
})
Q.append({
    "key": "paxos", "points": 4, "topic": "paxos-transactions", "calc": True,
    "blocks": [
        {"t": "b", "text": f"Fem akseptorer kjører Basic Paxos med flertallskvorum. Forslagsstilleren P4 ønsker verdien {PAXOS_OWN} og sender Prepare med tidsstempel {{4, P4}}. Tidsstempler sammenlignes først på tallet og deretter på id (ved likt tall vinner høyest id). P4 får Promise fra kvorumet i tabellen. Hvilken verdi må P4 sende i Accept?"},
        {"t": "table", "rows": _paxos_rows()},
    ],
    "options": ["Rosa", "Lilla", "Gul", "Ingen verdi; P4 må starte på nytt med et høyere tidsstempel"],
    "answer": 1,
    "why": "Hvis noen Promise inneholder en tidligere akseptert verdi, må forslagsstilleren bruke verdien fra den med høyest tidsstempel. {3, P2} er høyere enn {3, P1} (likt tall, høyere id), så P4 må foreslå Lilla. Egen verdi (Rosa) er bare lov når ingen løfter bærer en akseptert verdi, og P4 har allerede et kvorum, så den trenger ikke starte på nytt.",
})
Q.append({
    "key": "rec", "points": 4, "topic": "paxos-transactions", "calc": True,
    "blocks": [
        {"t": "b", "text": "Fire prosesser som deltok i ulike 2PC-transaksjoner, krasjet og starter opp igjen. Tabellen viser rollen og den siste tilstanden hver av dem har i loggen. Hva gjør hver av dem ved gjenoppretting, ifølge tabellen for 2PC i forelesningen?"},
        {"t": "table", "rows": _rec_rows()},
    ],
    "options": ["A: AbortTransaction, B: AbortTransaction, C: HaveCommitted, D: DoCommit",
                "A: GetDecision, B: GetDecision, C: ingenting, D: DoCommit",
                "A: AbortTransaction, B: DoCommit, C: HaveCommitted, D: ingenting",
                "A: GetDecision, B: AbortTransaction, C: HaveCommitted, D: DoCommit"],
    "answer": 3,
    "why": "En deltaker i Ready har stemt Ja og vet ikke utfallet, så den må spørre koordinatoren (GetDecision); å avbryte på egen hånd etter Ja-stemmen kan bryte atomisiteten. En koordinator i Ready har ikke logget noen beslutning og kan trygt avbryte. En deltaker i Committed sender HaveCommitted, og en koordinator i Committed sender DoCommit på nytt til deltakerne.",
})
Q.append({
    "points": 3, "topic": "paxos-transactions", "calc": False,
    "blocks": [{"t": "b", "text": "I en 2PC-transaksjon har koordinatoren krasjet etter at alle deltakerne stemte Ja, og alle gjenlevende deltakere er i Ready. De kan ikke avgjøre utfallet og må vente; dette kalles blokkering. Hva sier forelesningen om 3PC i denne sammenhengen?"}],
    "options": ["3PC lar en deltaker i Ready committe på egen hånd etter et tidsavbrudd, og bryter derfor atomisiteten",
                "3PC blokkerer i færre tilfeller, men gir høyere kostnad under normal drift, og hvis nettet kan partisjoneres, kan blokkering uansett ikke unngås",
                "3PC fjerner blokkering helt, også ved nettverkspartisjoner, og har derfor erstattet 2PC i praksis",
                "3PC krever bare at et flertall av deltakerne stemmer Ja for å committe"],
    "answer": 1,
    "why": "Forelesningen sier at mer avanserte protokoller som 3PC blokkerer i færre tilfeller, men har høyere overhead under normal drift, at 2PC er den mest brukte protokollen, og at blokkering ikke kan unngås hvis nettet kan partisjoneres. Commit krever fortsatt at alle stemmer Ja (validity), og ingen deltaker kan committe ensidig.",
})
Q.append({
    "points": 3, "topic": "paxos-transactions", "calc": False,
    "blocks": [{"t": "b", "text": "Transaksjon T1 skriver x = 500. Før T1 er ferdig, leser T2 x = 500 og bruker verdien i en beregning. Deretter avbryter (abort) T1, slik at T2 har brukt en verdi som aldri ble gjeldende, og T2 må også avbrytes. Hvilken ACID-egenskap er truet, og hvilken låsemekanisme hindrer at det skjer?"}],
    "options": ["Holdbarhet (durability); at koordinatoren logger beslutningen før DoCommit",
                "Atomisitet (atomicity); vanlig tofaselåsing der en transaksjon kan slippe låser så snart den har fått alle låsene den trenger",
                "Konsistens (consistency); at hver deltaker stemmer i CanCommit?",
                "Isolasjon (isolation); streng tofaselåsing (strict two-phase locking), der låsene holdes til transaksjonen har committet eller avbrutt"],
    "answer": 3,
    "why": "T2 ser en uferdig verdi fra T1 (dirty read), så transaksjonene er ikke isolert fra hverandre, og avbruddet forplanter seg (cascading abort). Streng 2PL holder låsene til commit eller abort, så T2 kan ikke lese x før T1 er ferdig. Vanlig 2PL kan slippe låser før commit og hindrer derfor ikke dette, og logging og CanCommit? handler om atomisk commit, ikke om isolasjon.",
})

EXAM = {
    "id": "ekstra-rutgers",
    "title": "Ekstra: Rutgers-temaer",
    "kind": "Ekstra øvingssett: nye oppgaver på temaene i Rutgers CS 417 sine eksamener (ikke en ekte eksamen)",
    "minutes": 240,
    "source": "Rutgers CS 417 (Paul Krzyzanowski), eksamen 2 og 3, 2022–2026",
    "external": True,
    "questions": Q,
}
