"""Ekstra øvingssett for IN5020: 30 nye flervalgsoppgaver på temaene i eksamener fra Wellington (NWEN 401),
Chalmers (TDA596), CMU (15-440) og Uppsala. Oppgavene er nyskrevne; kildene er bare brukt for å se hvilke
begreper som testes.

Every calculation question keeps its scenario as data below, and computed() recomputes each key from it
(see scripts/exams.py). No figures: tables only.
"""

# ---------------------------------------------------------------- scenario data

# Q4: byte order. An Intel (little-endian) client packs this 32-bit integer in its native order; a SPARC
# (big-endian) server reads the four bytes without conversion.
BYTE_INT = 300

# Q6: invocation semantics. Balance, amount withdrawn, and how many replies are lost before one gets through.
RPC_START, RPC_AMOUNT, RPC_LOST_REPLIES = 1000, 100, 2

# Q16: Lamport clocks. Per process, its events in order: (name, kind, message).
LAM_RUN = {"P1": [("a", "send", "m1"), ("b", "local", None), ("c", "recv", "m3"), ("d", "send", "m4")],
           "P2": [("e", "local", None), ("f", "recv", "m1"), ("g", "send", "m2"), ("h", "local", None)],
           "P3": [("i", "local", None), ("j", "local", None), ("k", "recv", "m2"), ("l", "send", "m3"),
                  ("m", "recv", "m4")]}
LAM_ASK = ("c", "m")

# Q17: vector clocks. Same format; the options are pairs of events, exactly one pair is concurrent.
VC_RUN = {"P1": [("a", "local", None), ("b", "send", "n1"), ("c", "recv", "n3")],
          "P2": [("d", "recv", "n1"), ("e", "send", "n2"), ("f", "local", None), ("g", "recv", "n4")],
          "P3": [("h", "local", None), ("i", "send", "n3"), ("j", "recv", "n2"), ("k", "send", "n4")]}
VC_PAIRS = [("b", "j"), ("h", "c"), ("f", "i"), ("e", "k")]  # option order

# Q20: quorum replication. Any N_R replicas form a read quorum, any N_W replicas a write quorum.
Q_N, Q_NR, Q_NW = 9, 4, 5

# Q21: sequential consistency. History -> client -> operations in program order. ("w", var, value) writes,
# ("r", var, value) is a read that returned value. All variables start at 0.
SC_HIST = {"H1": {"K1": [("w", "x", 1), ("w", "y", 1)], "K2": [("r", "x", 0), ("r", "y", 1)]},
           "H2": {"K1": [("w", "x", 1)], "K2": [("w", "x", 2)],
                  "K3": [("r", "x", 2), ("r", "x", 1)], "K4": [("r", "x", 2), ("r", "x", 1)]},
           "H3": {"K1": [("w", "x", 1), ("r", "y", 0)], "K2": [("w", "y", 1), ("r", "x", 0)]}}

# Q22: Pastry. A's GUID, leaf set (l = 2), routing-table rows (row p = nodes sharing the first p hex digits with A).
PASTRY_A = "7C41A0"
PASTRY_LEAF = ["7C2E91", "7C3F05", "7C4D12", "7C5A80"]
PASTRY_ROWS = {0: ["0A3B11", "1F0C42", "3E7D90", "5B2A07", "9C11E4", "B40F6D", "E2A7C3"],
               1: ["70E1A9", "72B4C0", "75D3F2", "7A0E58", "7F9B21"],
               2: ["7C0B34", "7C1A07", "7C5F10", "7C8E21", "7CD403"]}
PASTRY_D = "7C5833"

# Q24: Paxos with majority quorums; f acceptors may crash.
PAXOS_F = 3

# Q26: 2PC recovery (L10 table). (name, role, state logged before the crash).
RECOVER_ACTION = {("koordinator", "init"): "ingenting", ("koordinator", "ready"): "AbortTransaction(T)",
                  ("koordinator", "committed"): "DoCommit(T)", ("koordinator", "performed"): "ingenting",
                  ("deltaker", "init"): "ingenting", ("deltaker", "ready"): "GetDecision(T)",
                  ("deltaker", "committed"): "HaveCommitted(T)"}
RECOVERING = [("R1", "koordinator", "ready"), ("R2", "deltaker", "ready"),
              ("R3", "deltaker", "committed"), ("R4", "koordinator", "committed")]

# Q27: playout buffer. Packet i is sent at (i-1)*period; delays in ms; playback of packet 1 starts B ms after it
# arrives, then one packet every period ms.
JIT_PERIOD, JIT_B = 20, 40
JIT_DELAYS = [45, 60, 50, 90, 70, 55, 120, 80]

# Q28: token bucket vs leaky bucket. Arrivals at the start of each tick (before sending).
TB_B, TB_R, LB_R = 4, 2, 2
TB_ARRIVALS = [7, 0, 0, 5, 0, 1]

# Q30: playout delay and buffer memory for a CBR stream with delay between DMIN and DMAX.
BUF_MBIT, BUF_DMIN, BUF_DMAX = 4, 30, 210


# ---------------------------------------------------------------- calculations

def _run_clocks(run, kind):
    procs = list(run)
    idx = {p: i for i, p in enumerate(procs)}
    pos = {p: 0 for p in procs}
    local = {p: [0] * len(procs) if kind == "vc" else 0 for p in procs}
    sent, clock = {}, {}
    while any(pos[p] < len(run[p]) for p in procs):
        moved = False
        for p in procs:
            while pos[p] < len(run[p]):
                e, k, m = run[p][pos[p]]
                if k == "recv" and m not in sent: break
                if kind == "vc":
                    v = local[p][:]
                    if k == "recv": v = [max(a, b) for a, b in zip(v, sent[m])]
                    v[idx[p]] += 1
                else:
                    v = (max(local[p], sent[m]) if k == "recv" else local[p]) + 1
                if k == "send": sent[m] = v
                clock[e] = local[p] = v
                pos[p] += 1
                moved = True
        assert moved, "receive before send: deadlock"
    return clock


def _concurrent(u, v):
    return not all(a <= b for a, b in zip(u, v)) and not all(b <= a for a, b in zip(u, v))


def _run_rows(run):
    dest = {m: p for p, evs in run.items() for _, k, m in evs if k == "recv"}
    rows = [["Prosess", "Hendelser i rekkefølge"]]
    for p, evs in run.items():
        parts = []
        for e, k, m in evs:
            if k == "send": parts.append(f"{e}: sender {m} til {dest[m]}")
            elif k == "recv": parts.append(f"{e}: mottar {m}")
            else: parts.append(f"{e}: lokal hendelse")
        rows.append([p, "; ".join(parts)])
    return rows


QV_OK = "Ingen problemer: både lese- og skrivekvorumene overlapper slik de skal"
QV_READ = "En lesing kan gå glipp av den siste skrivingen, fordi et lesekvorum og et skrivekvorum kan være disjunkte"
QV_WRITE = "To samtidige skrivinger kan utføres på to disjunkte replikasett og få samme versjonsnummer, fordi to skrivekvorumer ikke trenger å overlappe"
QV_BOTH = "Både lesinger og skrivinger er utrygge, fordi både N_R + N_W og 2·N_W er for små"


def _quorum_verdict():
    rw, ww = Q_NR + Q_NW > Q_N, 2 * Q_NW > Q_N
    return {(True, True): QV_OK, (False, True): QV_READ, (True, False): QV_WRITE, (False, False): QV_BOTH}[(rw, ww)]


def _seq_consistent(hist):
    clients = list(hist)

    def go(pos, mem):
        if all(pos[c] == len(hist[c]) for c in clients): return True
        for c in clients:
            if pos[c] == len(hist[c]): continue
            op, var, val = hist[c][pos[c]]
            if op == "r" and mem.get(var, 0) != val: continue
            m2 = dict(mem)
            if op == "w": m2[var] = val
            p2 = dict(pos); p2[c] += 1
            if go(p2, m2): return True
        return False

    return go({c: 0 for c in clients}, {})


def _names(xs):
    xs = list(xs)
    if len(xs) == 1: return f"Bare {xs[0]}"
    return ", ".join(xs[:-1]) + " og " + xs[-1]


def _pastry_next():
    d, a = int(PASTRY_D, 16), int(PASTRY_A, 16)
    leaf = [int(x, 16) for x in PASTRY_LEAF]
    lo, hi = min(leaf), max(leaf)
    for row in PASTRY_ROWS.values():  # a consistent leaf set: no routing-table node lies inside its range
        for g in row: assert not lo <= int(g, 16) <= hi, g
    if lo <= d <= hi:
        return min(PASTRY_LEAF + [PASTRY_A], key=lambda g: abs(int(g, 16) - d))
    p = next(k for k in range(6) if PASTRY_D[k] != PASTRY_A[k])
    hits = [g for g in PASTRY_ROWS[p] if g[:p + 1] == PASTRY_D[:p + 1]]
    assert len(hits) == 1
    return hits[0]


def _paxos_min_n():
    return next(n for n in range(1, 100) if n - PAXOS_F >= n // 2 + 1)


def _late_packets():
    a1 = JIT_DELAYS[0]
    late = []
    for i, d in enumerate(JIT_DELAYS, 1):
        arrive = (i - 1) * JIT_PERIOD + d
        play = a1 + JIT_B + (i - 1) * JIT_PERIOD
        assert arrive != play, "avoid ties"
        if arrive > play: late.append(str(i))
    return late


def _late_text(late):
    if not late: return "Ingen pakker"
    if len(late) == 1: return f"Bare pakke {late[0]}"
    return "Pakke " + ", ".join(late[:-1]) + " og " + late[-1]


def _buckets():
    tokens, q, tb = TB_B, 0, []
    for t, arr in enumerate(TB_ARRIVALS, 1):
        if t > 1: tokens = min(TB_B, tokens + TB_R)
        q += arr
        n = min(tokens, q)
        tokens, q = tokens - n, q - n
        tb.append(n)
    q, lb = 0, []
    for arr in TB_ARRIVALS:
        q += arr
        n = min(LB_R, q)
        q -= n
        lb.append(n)
    return tb, lb


def _bucket_text(tb, lb):
    return "Token bucket: " + ", ".join(map(str, tb)) + " – leaky bucket: " + ", ".join(map(str, lb))


def _buffer_text():
    mem = BUF_MBIT * 1_000_000 * (BUF_DMAX - BUF_DMIN) / 1000 / 8 / 1000
    assert mem == int(mem)
    return f"D = {BUF_DMAX} ms og minst {int(mem)} kB"


def _fmt(n): return f"{n:,}".replace(",", " ")


def _match(qno, text_or_pred):
    opts = EXAM["questions"][qno - 1]["options"]
    pred = text_or_pred if callable(text_or_pred) else (lambda o: o == text_or_pred)
    hits = [i for i, o in enumerate(opts) if pred(o)]
    assert len(hits) == 1, (qno, hits)
    return hits[0]


def _qno(tag):
    hits = [i for i, q in enumerate(EXAM["questions"], 1) if q.get("tag") == tag]
    assert len(hits) == 1, tag
    return hits[0]


def computed():
    out = {}
    n = _qno("byte")
    out[n] = _match(n, _fmt(int.from_bytes(BYTE_INT.to_bytes(4, "little"), "big")))
    n = _qno("rpc")
    alo = RPC_START - RPC_AMOUNT * (RPC_LOST_REPLIES + 1)
    amo = RPC_START - RPC_AMOUNT
    out[n] = _match(n, f"(i) {alo} kr, (ii) {amo} kr")
    n = _qno("lamport")
    lam = _run_clocks(LAM_RUN, "lamport")
    out[n] = _match(n, " og ".join(f"{e} = {lam[e]}" for e in LAM_ASK))
    n = _qno("vc")
    vc = _run_clocks(VC_RUN, "vc")
    conc = [f"{x} og {y}" for x, y in VC_PAIRS if _concurrent(vc[x], vc[y])]
    assert len(conc) == 1
    out[n] = _match(n, conc[0])
    n = _qno("quorum")
    out[n] = _match(n, _quorum_verdict())
    n = _qno("seqcons")
    out[n] = _match(n, _names(h for h in SC_HIST if _seq_consistent(SC_HIST[h])))
    n = _qno("pastry")
    out[n] = _match(n, lambda o: o.startswith(_pastry_next()))
    n = _qno("paxosn")
    out[n] = _match(n, f"{_paxos_min_n()} akseptorer")
    n = _qno("2pc")
    out[n] = _match(n, ", ".join(f"{r}: {RECOVER_ACTION[(role, st)]}" for r, role, st in RECOVERING))
    n = _qno("jitter")
    out[n] = _match(n, _late_text(_late_packets()))
    n = _qno("buckets")
    out[n] = _match(n, _bucket_text(*_buckets()))
    n = _qno("buffer")
    out[n] = _match(n, _buffer_text())
    return out


def scenes():
    return {}


# ---------------------------------------------------------------- tables

def _sc_rows():
    def op(o):
        k, var, val = o
        return f"skriv({var}, {val})" if k == "w" else f"les({var}) → {val}"
    clients = sorted({c for h in SC_HIST.values() for c in h})
    rows = [["Historie"] + clients]
    for name, h in SC_HIST.items():
        rows.append([name] + [", ".join(op(o) for o in h[c]) if c in h else "–" for c in clients])
    return rows


def _pastry_rows():
    rows = [[f"Tabell hos A = {PASTRY_A}", "Noder (GUID)"],
            ["Leaf set (l = 2)", ", ".join(PASTRY_LEAF)]]
    prefix = {0: "deler ingen sifre med A", 1: f"deler prefikset {PASTRY_A[:1]}",
              2: f"deler prefikset {PASTRY_A[:2]}", 3: f"deler prefikset {PASTRY_A[:3]}"}
    for p, row in PASTRY_ROWS.items():
        rows.append([f"Rad {p} ({prefix[p]})", ", ".join(row) if row else "(ingen oppføringer)"])
    return rows


STATE_NO = {("koordinator", "ready"): "Ready to commit: hadde sendt CanCommit?(T) og ventet på stemmene, ingen beslutning logget",
            ("deltaker", "ready"): "Ready: hadde stemt Ja, men ikke fått noen beslutning",
            ("deltaker", "committed"): "Committed: hadde utført DoCommit(T)",
            ("koordinator", "committed"): "Committed: hadde logget beslutningen commit, men ikke fått HaveCommitted(T) fra alle"}


def _recover_rows():
    return [["Prosess", "Rolle", "Tilstand i loggen da den krasjet"]] + \
           [[r, role, STATE_NO[(role, st)]] for r, role, st in RECOVERING]


def _jitter_rows():
    n = len(JIT_DELAYS)
    return [["Pakke"] + [str(i) for i in range(1, n + 1)],
            ["Sendt (ms)"] + [str((i - 1) * JIT_PERIOD) for i in range(1, n + 1)],
            ["Nettverksforsinkelse (ms)"] + [str(d) for d in JIT_DELAYS]]


Q = []

# ---- L01
Q.append({
    "points": 3, "topic": "intro", "calc": False,
    "blocks": [{"t": "b", "text": "Et team utviklet en bestillingsapplikasjon og testet den på et lokalnett der alt gikk raskt. I produksjon står serveren på et annet kontinent, og ett skjermbilde som gjør 150 små fjernkall etter hverandre (noen hundre byte hver), bruker nå flere sekunder. Nettet er stabilt og har god kapasitet. Hvilken feilaktig antakelse (fallacy) gjorde utviklerne?"}],
    "options": ["Båndbredden er uendelig (bandwidth is infinite)",
                "Topologien endrer seg ikke (the topology does not change)",
                "Latensen er null (latency is zero)",
                "Nettet er homogent (the network is homogeneous)"],
    "answer": 2,
    "why": "Hvert av de 150 sekvensielle kallene må vente en hel rundtur over et interkontinentalt nett, så det er forsinkelsen per melding som summerer seg, ikke datamengden. Meldingene er små og nettet har god kapasitet, så båndbredde er ikke flaskehalsen. Topologi og heterogenitet har ingenting med scenariet å gjøre.",
})

# ---- L02
Q.append({
    "points": 3, "topic": "system-models", "calc": False,
    "blocks": [{"t": "b", "text": "Hvilken påstand om interaksjonsmodellen (synkrone og asynkrone distribuerte systemer) er riktig?"}],
    "options": ["I et synkront distribuert system har tiden for hvert prosesseringssteg, tiden for å overføre en melding og klokkenes driftrate kjente grenser, så et tidsavbrudd (timeout) kan brukes til å avgjøre at en prosess har krasjet",
                "Internett er et synkront system, fordi TCP leverer alle meldinger pålitelig og i rekkefølge",
                "I et asynkront system kan meldinger bli forsinket vilkårlig lenge, men klokkenes driftrate har en kjent øvre grense",
                "Når klienten blokkerer til svaret på et RPC-kall kommer (synkront kall), oppfyller systemet den synkrone interaksjonsmodellen"],
    "answer": 0,
    "why": "Den synkrone modellen krever kjente grenser for prosesseringstid, meldingsforsinkelse og klokkedrift, og da kan tidsavbrudd brukes til sikker feildeteksjon. Internett er i bunn og grunn asynkront; TCP gir pålitelighet, ikke tidsgrenser. I et asynkront system kan også klokkedriften være vilkårlig stor, og et blokkerende (synkront) kall sier bare noe om kallets semantikk, ikke om tidsgrenser i systemet.",
})
Q.append({
    "points": 3, "topic": "system-models", "calc": False,
    "blocks": [
        {"t": "b", "text": "Hvilken feilklasse i feilmodellen beskriver hver av de tre situasjonene?"},
        {"t": "ol", "items": [["(i)", " Serveren har lagt svaret i sin utgående meldingsbuffer, men en overfylt ruter kaster det, så det kommer aldri inn i klientens innkommende buffer."],
                              ["(ii)", " En prosess fullfører send-operasjonen, men meldingen havner aldri i den utgående bufferen fordi operativsystemet er tomt for bufferplass."],
                              ["(iii)", " En prosess stopper og forblir stoppet, men de andre prosessene har ingen måte å skille den fra en prosess som bare er veldig treg."]]},
    ],
    "options": ["(i) mottaksomisjon (receive omission), (ii) sendeomisjon, (iii) fail-stop",
                "(i) kanalomisjon (omission i kanalen), (ii) sendeomisjon (send omission), (iii) krasj (crash)",
                "(i) kanalomisjon, (ii) mottaksomisjon, (iii) fail-stop",
                "(i) vilkårlig (bysantinsk) feil, (ii) sendeomisjon, (iii) krasj"],
    "answer": 1,
    "why": "En melding som har forlatt avsenderens utgående buffer, men aldri når mottakerens innkommende buffer, er en omisjonsfeil i kanalen; mottaksomisjon betyr at meldingen er i mottakerens buffer, men prosessen ikke tar den imot. (ii) er sendeomisjon per definisjon. I (iii) kan de andre ikke oppdage at prosessen har stoppet, og det er krasj; ved fail-stop kan andre prosesser oppdage tilstanden. Å kaste en melding er ikke vilkårlig oppførsel.",
})

# ---- L03 (+ Coulouris 4.3, RPC/RMI)
Q.append({
    "tag": "byte", "points": 4, "topic": "object-based", "calc": True,
    "blocks": [{"t": "b", "text": f"En klient på en Intel-maskin (little-endian) sender heltallet {BYTE_INT} som et 32-bits tall i sin egen byte-rekkefølge til en server på en SPARC-maskin (big-endian). Verken klient- eller serverstubben konverterer byte-rekkefølgen. Hvilken verdi tolker serveren de fire bytene som?"}],
    "options": [str(BYTE_INT), "19 660 800", "76 800", "738 263 040"],
    "answer": 3,
    "why": f"{BYTE_INT} = 0x0000012C, og Intel sender minst signifikante byte først: 2C 01 00 00. SPARC leser første byte som den mest signifikante, altså 0x2C010000 = 44·2^24 + 1·2^16 = 738 263 040. {BYTE_INT} ville bare kommet ut med konvertering (f.eks. CDR eller nettverksrekkefølge); 19 660 800 = 0x012C0000 og 76 800 = 0x00012C00 svarer til å flytte bytene feil antall plasser.",
})
Q.append({
    "points": 3, "topic": "object-based", "calc": False,
    "blocks": [{"t": "b", "text": "Hvilken påstand om ekstern datarepresentasjon og marshalling (CORBA CDR, Java-serialisering, XML) er riktig?"}],
    "options": ["CORBA CDR tar med typenavnet til hvert felt i meldingen, slik at mottakeren kan pakke ut data uten å kjenne IDL-typen",
                "Java-serialisering sender bare feltverdiene uten informasjon om klassen, siden begge sider uansett kjører Java",
                "I CORBA CDR sendes verdiene i avsenderens egen byte-rekkefølge, som angis i meldingen, og mottakeren snur bytene bare hvis dens egen rekkefølge er en annen",
                "XML gir mindre meldinger enn binære formater som CDR, fordi XML er tekstbasert og lesbart for mennesker"],
    "answer": 2,
    "why": "CDR bruker avsenderens byte-rekkefølge og merker meldingen med den, så konvertering skjer bare hos en mottaker med annen rekkefølge. CDR sender ikke typeinformasjon; begge sider kjenner typene fra IDL-en. Java-serialisering tar med klassenavn og versjonsnummer, og XML er nettopp lite plasseffektivt (L04: «ineffective space-wise»).",
})
Q.append({
    "tag": "rpc", "points": 4, "topic": "object-based", "calc": True,
    "blocks": [{"t": "b", "text": f"En konto har saldo {RPC_START} kr. Klienten gjør fjernkallet trekk(konto, {RPC_AMOUNT}). Forespørselen kommer frem til serveren hver gang den sendes, men de {RPC_LOST_REPLIES} første svarene går tapt; klienten sender forespørselen på nytt etter hvert tidsavbrudd, og svaret på den {RPC_LOST_REPLIES + 1}. forespørselen kommer frem. Hva er saldoen etterpå med (i) at-least-once-semantikk og (ii) at-most-once-semantikk?"}],
    "options": [f"(i) {RPC_START - RPC_AMOUNT * (RPC_LOST_REPLIES + 1)} kr, (ii) {RPC_START - RPC_AMOUNT} kr",
                f"(i) {RPC_START - RPC_AMOUNT} kr, (ii) {RPC_START - RPC_AMOUNT} kr",
                f"(i) {RPC_START - RPC_AMOUNT * (RPC_LOST_REPLIES + 1)} kr, (ii) {RPC_START - RPC_AMOUNT * (RPC_LOST_REPLIES + 1)} kr",
                f"(i) {RPC_START - RPC_AMOUNT * RPC_LOST_REPLIES} kr, (ii) {RPC_START - RPC_AMOUNT} kr"],
    "answer": 0,
    "why": f"At-least-once sender forespørselen på nytt uten duplikatfiltrering, og serveren utfører den hver gang: {RPC_LOST_REPLIES + 1} uttak gir {RPC_START - RPC_AMOUNT * (RPC_LOST_REPLIES + 1)} kr. At-most-once filtrerer duplikater og sender det lagrede svaret fra historikken på nytt, så uttaket utføres bare én gang: {RPC_START - RPC_AMOUNT} kr. trekk er ikke idempotent, og derfor gir de to semantikkene ulikt resultat; {RPC_START - RPC_AMOUNT * RPC_LOST_REPLIES} kr teller bare gjentakelsene og glemmer den første utførelsen.",
})
Q.append({
    "points": 3, "topic": "object-based", "calc": False,
    "blocks": [
        {"t": "b", "text": "Et system bruker at-least-once-semantikk, så et kall kan bli utført flere ganger. For hvilke av operasjonene er det likevel ufarlig fordi de er idempotente?"},
        {"t": "ol", "items": [["(i)", " hentSaldo(konto)"],
                              ["(ii)", " settAdresse(kunde, \"Storgata 1\")"],
                              ["(iii)", " settInn(konto, 200)"],
                              ["(iv)", " HTTP PUT /kunder/17 med hele kundeposten"],
                              ["(v)", " leggTilLinje(logg, tekst)"]]},
    ],
    "options": ["(i) og (ii)",
                "(i), (ii) og (iv)",
                "(i), (ii), (iii) og (iv)",
                "(i), (iv) og (v)"],
    "answer": 1,
    "why": "En idempotent operasjon gir samme tilstand om den utføres én eller flere ganger. Å lese, å sette en verdi til en fast verdi og å erstatte en hel ressurs med PUT er idempotente. settInn øker saldoen hver gang, og leggTilLinje legger til en ny linje hver gang, så de gir ulikt resultat ved gjentakelse.",
})
Q.append({
    "points": 3, "topic": "object-based", "calc": False,
    "blocks": [
        {"t": "b", "text": "Gitt følgende Java RMI-grensesnitt, der klassen Adresse implementerer Serializable (men ikke Remote) og Bok er et fjerngrensesnitt (extends Remote). En klient kaller adresse() og finnBok(\"123\"). Hva får klienten?"},
        {"t": "code", "text": "interface Bibliotek extends Remote {\n    Adresse adresse() throws RemoteException;\n    Bok finnBok(String isbn) throws RemoteException;\n}"},
    ],
    "options": ["En proxy for Adresse-objektet og en kopi av Bok-objektet",
                "Kopier av begge objektene, fordi alle returverdier i Java RMI overføres ved verdi",
                "Proxyer for begge objektene, slik at endringer klienten gjør i Adresse, også skjer på serveren",
                "En kopi av Adresse-objektet og en proxy (stub) for det eksterne Bok-objektet"],
    "answer": 3,
    "why": "I Java RMI overføres ikke-eksterne objekter ved verdi (serialisert kopi), mens eksterne objekter overføres ved referanse, dvs. at klienten får en proxy som holder objektets fjernreferanse. Endringer i Adresse-kopien påvirker derfor ikke serveren, mens kall på Bok-proxyen går til objektet på serveren.",
})
Q.append({
    "points": 3, "topic": "object-based", "calc": False,
    "blocks": [{"t": "b", "text": "En klient skrevet i Java skal kalle et CORBA-objekt implementert i C++ på en annen maskinarkitektur. Hvilken påstand er riktig?"}],
    "options": ["Grensesnittet beskrives i CORBA IDL, som er uavhengig av programmeringsspråk; språkbindinger (language mappings) oversetter IDL til Java og C++, og ORB-en skjuler lokasjon, språk, plattform og protokoll",
                "CORBA IDL er et fullstendig programmeringsspråk, så servanten implementeres direkte i IDL og kjøres av ORB-en",
                "Som Java RMI krever CORBA at klient og server skrives i samme språk, men tillater ulike operativsystemer",
                "ORB-en skjuler hvor objektet befinner seg, men klientprogrammet må selv konvertere byte-rekkefølgen og velge transportprotokoll"],
    "answer": 0,
    "why": "CORBA har en felles objektmodell uttrykt i IDL, og språkbindinger mapper den til hvert implementasjonsspråk; klienter kan kalle objekter uten å bry seg om lokasjon, språk, OS, protokoll eller maskinvare. IDL er syntaktisk lik C++, men ikke beregningsmessig komplett, så implementasjonen skrives i et vanlig språk. Det er Java RMI som er begrenset til Java, og marshalling og byte-rekkefølge håndteres av stubbene og ORB-en.",
})
Q.append({
    "points": 3, "topic": "object-based", "calc": False,
    "blocks": [
        {"t": "b", "text": "Hvilken CORBA-objekttjeneste (object service) passer best til hver av de tre behovene?"},
        {"t": "ol", "items": [["(i)", " Finne objektreferansen til skriveren som er registrert under navnet «skriver-3-etg»."],
                              ["(ii)", " Finne en hvilken som helst skrivertjeneste med egenskapene «farge» og «A3», uten å kjenne noe navn."],
                              ["(iii)", " La mange forbrukere bli varslet når en skriver går tom for papir, uten at skriveren kjenner forbrukerne."]]},
    ],
    "options": ["(i) Trading, (ii) Naming, (iii) Event",
                "(i) Naming, (ii) Properties, (iii) Concurrency",
                "(i) Naming, (ii) Trading, (iii) Event",
                "(i) Naming, (ii) Trading, (iii) Persistence"],
    "answer": 2,
    "why": "Naming-tjenesten slår opp en objektreferanse fra et navn (som telefonkatalogens «hvite sider»), og Trading-tjenesten finner objekter ut fra hvilken tjeneste de tilbyr og egenskapene deres («gule sider»). Event-tjenesten lar leverandører og forbrukere kommunisere asynkront og frikoblet. Properties knytter attributter til objekter, Concurrency gir låser, og Persistence lagrer objekttilstand.",
})
Q.append({
    "points": 3, "topic": "object-based", "calc": False,
    "blocks": [{"t": "b", "text": "En objektserver er satt opp slik at objektadapteren oppretter et objekt først når den første forespørselen til det kommer, og fjerner det igjen når ingen klienter lenger er bundet til det. Hvilken aktiveringspolicy er dette, og hva er konsekvensen?"}],
    "options": ["Persistente objekter: objektet overlever serveren, men alle kall må gå via en navnetjeneste",
                "Transiente objekter: objektet bruker serverens ressurser bare når det trengs, men det første kallet tar lengre tid fordi objektet må opprettes først",
                "Transiente objekter: alle objektene opprettes når serveren starter, så første kall er raskt, men ressursene brukes også når ingen klient bruker objektet",
                "Delt kode og data: alle objekter av samme klasse deler én instans, så det er ingen ressursbruk per objekt"],
    "answer": 1,
    "why": "L03 beskriver transiente objekter som opprettes ved første kall og ødelegges når ingen klient er bundet lenger: fordelen er at ressursene bare brukes når de trengs, ulempen er at kallet tar tid fordi objektet først må lages. Å opprette alle ved oppstart er den alternative policyen, som har motsatt avveining. Objektadapteren grupperer objekter etter slike policyer.",
})

# ---- L04
Q.append({
    "points": 3, "topic": "components-web", "calc": False,
    "blocks": [{"t": "b", "text": "I et system bygd på distribuerte objekter inneholder hver forretningsmetode egen kode for å starte og avslutte transaksjoner, sjekke tilgangsrettigheter og håndtere objektets livssyklus. Hvordan løser komponentbasert mellomvare (som EJB eller CCM) dette?"}],
    "options": ["Komponentene arver fra en felles basisklasse for transaksjoner og sikkerhet, siden arv er den grunnleggende komposisjonsmekanismen i komponentmodeller",
                "Transaksjons- og sikkerhetskoden flyttes inn i klientstubben som genereres fra IDL",
                "Hver komponent får sin egen database, så distribuerte transaksjoner blir unødvendige",
                "En container gir implisitt mellomvare: den fanger opp (intercepts) innkommende kall og legger på transaksjoner, sikkerhet og livssyklushåndtering, slik at komponenten bare inneholder forretningslogikk"],
    "answer": 3,
    "why": "Problemet er eksplisitt mellomvare: applikasjonslogikken er sammenfiltret med kall til tjenester for transaksjoner, sikkerhet og livssyklus. Komponentbasert mellomvare innfører en container som avskjærer kall og tilbyr disse tjenestene implisitt, slik at de kan endres uten å endre applikasjonskoden. Komponenter settes sammen ved komposisjon, ikke arv, og stubber håndterer kommunikasjon, ikke transaksjoner.",
})
Q.append({
    "points": 3, "topic": "components-web", "calc": False,
    "blocks": [{"t": "b", "text": "Komponenten Visning kaller metoden hentTemperatur() på komponenten Sensor, og temperaturverdiene flyter fra Sensor til Visning. Hvordan beskrives dette i komponentmodellen?"}],
    "options": ["hentTemperatur() er i Sensors tilbudte (provided) grensesnitt og i Visnings påkrevde (required) grensesnitt, og bindingen går fra Visning til Sensor",
                "hentTemperatur() er i Visnings tilbudte grensesnitt, fordi det er Visning som mottar dataene",
                "Bindingen går fra Sensor til Visning, fordi bindingen følger retningen på dataflyten",
                "Sensor har et påkrevd grensesnitt mot Visning, fordi Sensor trenger noen som viser temperaturen"],
    "answer": 0,
    "why": "Et påkrevd grensesnitt er mengden metodekall en komponent kan gjøre, og et tilbudt grensesnitt er metodene den implementerer. Visning kaller, Sensor implementerer. Bindingen mellom påkrevd og tilbudt grensesnitt følger retningen på metodekallene, ikke dataflyten (L04), så det at temperaturen flyter motsatt vei, endrer ikke dette.",
})
Q.append({
    "points": 3, "topic": "components-web", "calc": False,
    "blocks": [
        {"t": "b", "text": "Hva skjer når en klient kaller kjopBillett() på denne EJB-komponenten?"},
        {"t": "code", "text": "@Stateless\n@TransactionManagement(CONTAINER)\npublic class Billettkontor implements Bestilling {\n    @TransactionAttribute(TransactionAttributeType.REQUIRED)\n    public void kjopBillett(String kunde, int sete) {\n        reserverSete(sete);\n        belastKunde(kunde);\n    }\n}"},
    ],
    "options": ["Bønnen må selv kalle ut.begin() og ut.commit() på en injisert UserTransaction, ellers kjøres metoden uten transaksjon",
                "Klienten må starte en transaksjon før kallet; uten det kaster containeren et unntak",
                "Containeren starter en transaksjon (eller blir med i kallerens) når metoden kalles, og committer eller avbryter den når metoden er ferdig; bønnekoden inneholder ingen transaksjonskall",
                "Siden bønnen er tilstandsløs (stateless), kan den ikke delta i transaksjoner"],
    "answer": 2,
    "why": "Dette er containerstyrte (container-managed) transaksjoner: annotasjonen REQUIRED ber containeren sørge for at metoden kjører i en transaksjon, og containeren legger inn kallene til transaksjonstjenesten. ut.begin()/ut.commit() hører til bønnestyrte (bean-managed) transaksjoner. Et krav om at kalleren allerede har en transaksjon, er attributtet MANDATORY, ikke REQUIRED, og tilstandsløse bønner kan fint delta i transaksjoner.",
})
Q.append({
    "points": 3, "topic": "components-web", "calc": False,
    "blocks": [
        {"t": "b", "text": "En web-tjeneste er beskrevet med WSDL. Hvilken del av beskrivelsen må endres i hvert av tilfellene?"},
        {"t": "ol", "items": [["(i)", " Tjenesten skal tilbys over ren HTTP i stedet for SOAP."],
                              ["(ii)", " Tjenesten flyttes til en ny URI, men protokollen er den samme."]]},
    ],
    "options": ["(i) interface, (ii) binding",
                "(i) binding, (ii) service",
                "(i) message, (ii) types",
                "(i) binding, (ii) interface"],
    "answer": 1,
    "why": "Den abstrakte delen av WSDL (types, messages, interface) beskriver hva tjenesten gjør; den konkrete delen beskriver hvordan og hvor. Binding angir kommunikasjonsprotokollen (f.eks. SOAP, HTTP eller MIME), og service angir endepunktadressene, én per binding. Grensesnittet og meldingstypene er uendret i begge tilfellene.",
})

# ---- L05
Q.append({
    "tag": "lamport", "points": 4, "topic": "time-coordination", "calc": True,
    "blocks": [
        {"t": "b", "text": f"Tre prosesser har hendelsene nedenfor, i den rekkefølgen de skjer i hver prosess. Alle klokker starter på 0. Hver hendelse øker klokken med 1, en sendehendelse tar med klokkeverdien i meldingen, og ved mottak settes klokken til max(egen, meldingens) + 1. Hva er Lamport-tidsstemplene til {LAM_ASK[0]} og {LAM_ASK[1]}?"},
        {"t": "table", "rows": _run_rows(LAM_RUN)},
    ],
    "options": ["c = 3 og m = 6", "c = 5 og m = 7", "c = 6 og m = 6", "c = 6 og m = 8"],
    "answer": 3,
    "why": "a = 1, b = 2; e = 1, f = max(1, 1) + 1 = 2, g = 3, h = 4; i = 1, j = 2, k = max(2, 3) + 1 = 4, l = 5. Da blir c = max(2, 5) + 1 = 6 og d = 7, og m = max(5, 7) + 1 = 8. c = 3 overser meldingen m3, c = 5 / m = 7 glemmer +1 ved mottak, og m = 6 bruker bare P3 sin egen klokke uten å ta hensyn til m4.",
})
Q.append({
    "tag": "vc", "points": 4, "topic": "time-coordination", "calc": True,
    "blocks": [
        {"t": "b", "text": "Tre prosesser bruker vektorklokker. Hendelsene skjer i rekkefølgen nedenfor i hver prosess. Hvilket av hendelsesparene er samtidige (concurrent, e ∥ e′)?"},
        {"t": "table", "rows": _run_rows(VC_RUN)},
    ],
    "options": [f"{x} og {y}" for x, y in VC_PAIRS],
    "answer": 2,
    "why": "Vektorklokkene blir a = (1,0,0), b = (2,0,0), c = (3,0,2); d = (2,1,0), e = (2,2,0), f = (2,3,0), g = (2,4,4); h = (0,0,1), i = (0,0,2), j = (2,2,3), k = (2,2,4). f = (2,3,0) og i = (0,0,2) er ikke ≤ hverandre, så de er samtidige. b → d → e → j, h → i → c, og e → j → k, så de andre parene er ordnet av happened-before selv om de ligger i ulike prosesser.",
})
Q.append({
    "points": 3, "topic": "time-coordination", "calc": False,
    "blocks": [{"t": "b", "text": "La L(e) være Lamport-tidsstempelet til hendelsen e. Hvilken påstand er riktig?"}],
    "options": ["Hvis e → e′, er L(e) < L(e′), men L(e) < L(e′) betyr ikke at e → e′, og to samtidige hendelser i ulike prosesser kan ha samme tidsstempel",
                "L(e) < L(e′) er nok til å slå fast at e → e′",
                "To hendelser i ulike prosesser kan aldri få samme Lamport-tidsstempel",
                "Vektorklokker trengs fordi Lamport-klokker kan gå bakover når en melding med lavere tidsstempel mottas"],
    "answer": 0,
    "why": "Lamport-klokker oppfyller bare klokkebetingelsen e → e′ ⇒ L(e) < L(e′). Det omvendte gjelder ikke: samtidige hendelser kan få hvilke som helst tidsstempler, også like (f.eks. den første lokale hendelsen i to prosesser får begge 1). Lamport-klokker går aldri bakover, siden mottak tar max; vektorklokker trengs fordi de i tillegg gir e → e′ ⇔ V(e) < V(e′).",
})
Q.append({
    "points": 3, "topic": "time-coordination", "calc": False,
    "blocks": [{"t": "b", "text": "Hvilke antakelser gjør snapshot-algoritmen til Chandy og Lamport, slik den er presentert i kurset?"}],
    "options": ["Kanalene har en kjent øvre grense for forsinkelse (synkront system), men kan endre rekkefølgen på meldinger",
                "Ingen prosesser eller kanaler feiler, kanalene er FIFO, og hvert par av prosesser er forbundet med en kanal i hver retning",
                "Prosessene har synkroniserte fysiske klokker, slik at alle kan registrere tilstanden sin på samme tidspunkt",
                "Kanalene kan miste meldinger, fordi markøren sendes på nytt til alle naboene har bekreftet den"],
    "answer": 1,
    "why": "Algoritmen forutsetter at ingen prosess eller lenke feiler, at lenkene er FIFO, og et fullt nett med én lenke hver vei mellom hvert par. FIFO er avgjørende: markøren skiller meldinger sendt før og etter avsenderens opptak. Algoritmen trenger verken tidsgrenser eller fysiske klokker, og den har ingen retransmisjon av markører.",
})

# ---- L06
Q.append({
    "tag": "quorum", "points": 3, "topic": "replication", "calc": True,
    "blocks": [{"t": "b", "text": f"Et objekt er replikert på N = {Q_N} replikaer med kvorumbasert replikering. Hvilke som helst N_R = {Q_NR} replikaer utgjør et lesekvorum, og hvilke som helst N_W = {Q_NW} et skrivekvorum. En skriving gir objektet et nytt versjonsnummer, og en lesing velger svaret med høyest versjon. Hvilket problem har denne konfigurasjonen?"}],
    "options": [QV_OK, QV_READ, QV_BOTH, QV_WRITE],
    "answer": 1,
    "why": f"Kvorumene må oppfylle at alle lesekvorum overlapper alle skrivekvorum (N_R + N_W > N) og at alle skrivekvorum overlapper hverandre (2·N_W > N). Her er 2·N_W = {2 * Q_NW} > {Q_N}, så to skrivinger treffer alltid minst én felles replika, men N_R + N_W = {Q_NR + Q_NW} er ikke større enn {Q_N}: en lesing kan treffe {Q_NR} replikaer som alle står utenfor det siste skrivekvorumet, og da returnerer den en gammel verdi.",
})
Q.append({
    "tag": "seqcons", "points": 4, "topic": "replication", "calc": True,
    "blocks": [
        {"t": "b", "text": "Tabellen viser tre historier for replikerte variabler x og y, som begge starter på 0. Hver klient utfører operasjonene sine i den viste rekkefølgen, men hvordan operasjonene til ulike klienter ligger i tid i forhold til hverandre, er ukjent. Hvilke historier er sekvensielt konsistente (sequentially consistent)?"},
        {"t": "table", "rows": _sc_rows()},
    ],
    "options": ["Bare H2", "H1 og H2", "H2 og H3", "H1, H2 og H3"],
    "answer": 1,
    "why": "En historie er sekvensielt konsistent hvis det finnes én sammenfletting av alle operasjonene som respekterer hver klients rekkefølge og der hver lesing returnerer siste skrevne verdi. H1: les(x) → 0, skriv(x, 1), skriv(y, 1), les(y) → 1 fungerer. H2: skriv(x, 2), begge les → 2, skriv(x, 1), begge les → 1 fungerer, selv om K1 «skrev først» i nummereringen. H3 er ikke mulig: den siste operasjonen i sammenflettingen er en av lesingene, og da er begge skrivingene allerede utført, så den lesingen kan ikke returnere 0.",
})

# ---- L09
Q.append({
    "tag": "pastry", "points": 4, "topic": "p2p", "calc": True,
    "blocks": [
        {"t": "b", "text": f"Node A med GUID {PASTRY_A} i et Pastry-nettverk (heksadesimale GUID-er, forkortet til 6 sifre) mottar en melding adressert til D = {PASTRY_D}. Tabellen viser As leaf set og rutingtabell. Hvor sender A meldingen videre, etter rutingalgoritmen i Pastry?"},
        {"t": "table", "rows": _pastry_rows()},
    ],
    "options": ["7C5A80, fordi D ligger innenfor leaf set og 7C5A80 er numerisk nærmest D",
                "7C5F10, fordi den står i rad 2, kolonne 5 og deler prefikset 7C5 med D",
                "7C4D12, fordi den er As nærmeste etterfølger i leaf set",
                "A leverer meldingen selv, fordi A og D bare deler prefikset 7C"],
    "answer": 0,
    "why": "Algoritmen sjekker først leaf set: det dekker 7C2E91–7C5A80, og D = 7C5833 ligger innenfor, så meldingen går til elementet i leaf set med GUID nærmest D. Avstandene er 0x24D til 7C5A80, 0xB21 til 7C4D12 og 0x1693 til A, så 7C5A80 vinner. Prefiksruting via R[2][5] = 7C5F10 brukes bare når D ligger utenfor leaf set; 7C5F10 er dessuten lenger unna D (0x6DD).",
})
Q.append({
    "points": 3, "topic": "p2p", "calc": False,
    "blocks": [{"t": "b", "text": "Hvilken påstand om P2P-arkitekturer er riktig?"}],
    "options": ["I Napster går både indeksoppslaget og selve filoverføringen via den sentrale serveren",
                "Ustrukturerte overlays bygges etter en deterministisk prosedyre (f.eks. en distribuert hashtabell), og derfor finner de alltid et objekt som finnes",
                "I et strukturert overlay som Pastry bestemmer objektets GUID hvilken node som har ansvar for det (den numerisk nærmeste noden), slik at et oppslag kan rutes i O(log N) steg",
                "Strukturerte overlays trenger ikke vedlikehold når noder kommer og går, siden GUID-ene er tilfeldig fordelt"],
    "answer": 2,
    "why": "I et strukturert overlay (DHT) avgjør GUID-en deterministisk hvor et objekt hører hjemme, og Pastry ruter til den numerisk nærmeste noden i O(log N) steg. Napster bruker en sentral indeks for oppslag, men filene overføres direkte mellom nodene. Ustrukturerte overlays bygges med randomiserte algoritmer og gir ingen slik garanti, og Pastry må reparere leaf set og rutingtabeller når noder kommer, går eller feiler.",
})

# ---- L10
Q.append({
    "tag": "paxosn", "points": 3, "topic": "paxos-transactions", "calc": True,
    "blocks": [{"t": "b", "text": f"Basic Paxos skal kjøres med flertallskvorumer (majority quorums) av akseptorer. Opptil f = {PAXOS_F} akseptorer kan krasje (ingen bysantinske feil). Hvor mange akseptorer trengs minst for at en forslagsstiller fortsatt skal kunne samle et kvorum av Promise- og Accepted-svar?"}],
    "options": ["4 akseptorer", "6 akseptorer", "10 akseptorer", "7 akseptorer"],
    "answer": 3,
    "why": f"Med n akseptorer er et flertall ⌊n/2⌋ + 1, og etter f krasj må det fortsatt være så mange igjen: n − f ≥ ⌊n/2⌋ + 1, som gir n = 2f + 1 = {2 * PAXOS_F + 1}. Med 6 er flertallet 4, men bare 3 er igjen; med 4 er bare 1 igjen. 10 = 3f + 1 er grensen for bysantinske feil, som ikke er tilfellet her.",
})
Q.append({
    "points": 3, "topic": "paxos-transactions", "calc": False,
    "blocks": [{"t": "b", "text": "Basic Paxos kjøres med 5 akseptorer. Hvilken av endringene kan føre til at to ulike verdier blir valgt (dvs. bryter sikkerheten)?"}],
    "options": ["En forslagsstiller sender Accept så snart den har fått Promise fra 2 av de 5 akseptorene",
                "En forslagsstiller sender Prepare til alle 5 akseptorene og fortsetter når de 3 første har svart",
                "En akseptor som har gitt løfte til tidsstempel {5, P2}, ignorerer en senere Prepare med {4, P3}",
                "To forslagsstillere bruker samme sekvensnummer N, men tidsstempelet T = {N, id} har ulik id"],
    "answer": 0,
    "why": "Sikkerheten bygger på at to kvorumer alltid overlapper i minst én akseptor, slik at en ny forslagsstiller får vite om en verdi som kan være valgt. To mengder på 2 av 5 kan være disjunkte, så to forslagsstillere kan få akseptert hver sin verdi. Å sende til alle og vente på et flertall (3) er nettopp det L10 beskriver, å ignorere lavere tidsstempler er protokollen, og id-en i {N, id} gjør tidsstemplene unike.",
})
Q.append({
    "tag": "2pc", "points": 4, "topic": "paxos-transactions", "calc": True,
    "blocks": [
        {"t": "b", "text": "Fire prosesser som deltok i 2PC-transaksjonen T, krasjet og starter nå opp igjen. Hva gjør hver av dem, etter gjenopprettingsreglene for 2PC i kurset?"},
        {"t": "table", "rows": _recover_rows()},
    ],
    "options": ["R1: DoCommit(T), R2: AbortTransaction(T), R3: ingenting, R4: ingenting",
                "R1: AbortTransaction(T), R2: GetDecision(T), R3: HaveCommitted(T), R4: DoCommit(T)",
                "R1: AbortTransaction(T), R2: AbortTransaction(T), R3: HaveCommitted(T), R4: DoCommit(T)",
                "R1: CanCommit?(T) på nytt, R2: GetDecision(T), R3: ingenting, R4: DoCommit(T)"],
    "answer": 1,
    "why": "En koordinator som krasjet i Ready uten logget beslutning, kan avbryte: ingen deltaker kan ha fått DoCommit. En deltaker i Ready har stemt Ja og er usikker, så den må spørre koordinatoren med GetDecision(T); den kan ikke lenger avbryte ensidig. En deltaker i Committed sender HaveCommitted(T), og en koordinator med logget commit sender DoCommit(T) på nytt til deltakerne.",
})

# ---- L11
Q.append({
    "tag": "jitter", "points": 4, "topic": "multimedia", "calc": True,
    "blocks": [
        {"t": "b", "text": f"En lydkilde sender én pakke hvert {JIT_PERIOD}. ms. Mottakeren bruker en avspillingsbuffer (playout buffer): pakke 1 spilles av {JIT_B} ms etter at den ankom, og deretter spilles én pakke hvert {JIT_PERIOD}. ms i rekkefølge. En pakke som ankommer etter sitt avspillingstidspunkt, gir et hull i avspillingen. Hvilke pakker kommer for sent?"},
        {"t": "table", "rows": _jitter_rows()},
    ],
    "options": ["Ingen pakker", "Bare pakke 7", "Pakke 4 og 7", "Pakke 4, 7 og 8"],
    "answer": 2,
    "why": f"Pakke 1 ankommer ved {JIT_DELAYS[0]} ms og spilles ved {JIT_DELAYS[0] + JIT_B} ms; pakke i spilles {JIT_PERIOD}·(i−1) ms senere og sendes også {JIT_PERIOD}·(i−1) ms senere. En pakke er dermed for sen når forsinkelsen er større enn {JIT_DELAYS[0]} + {JIT_B} = {JIT_DELAYS[0] + JIT_B} ms: det gjelder pakke 4 ({JIT_DELAYS[3]} ms) og pakke 7 ({JIT_DELAYS[6]} ms). Pakke 8 ({JIT_DELAYS[7]} ms) rekker det akkurat. Bufferen gjør variabel forsinkelse om til fast forsinkelse, men bare for jitter den er stor nok til.",
})
Q.append({
    "tag": "buckets", "points": 4, "topic": "multimedia", "calc": True,
    "blocks": [
        {"t": "b", "text": f"En avsender former trafikken sin. Pakker kommer inn i begynnelsen av hver tikk (før sending), med antall per tikk som i tabellen. To varianter sammenlignes: (a) Token bucket som rommer {TB_B} tokens og er full ved starten av tikk 1; fra og med tikk 2 legges {TB_R} tokens til i begynnelsen av hver tikk, men aldri mer enn {TB_B} totalt, og hver sendt pakke bruker ett token. (b) Leaky bucket som sender høyst {LB_R} pakker per tikk. Begge har ubegrenset kø, og ventende pakker sendes så tidlig som mulig. Hvor mange pakker sendes i hver av tikkene 1–6?"},
        {"t": "table", "rows": [["Tikk"] + [str(t) for t in range(1, len(TB_ARRIVALS) + 1)],
                                ["Pakker som kommer"] + [str(a) for a in TB_ARRIVALS]]},
    ],
    "options": ["Token bucket: 4, 2, 1, 2, 2, 2 – leaky bucket: 2, 2, 2, 2, 2, 2",
                "Token bucket: 2, 2, 2, 2, 2, 2 – leaky bucket: 4, 2, 1, 3, 2, 1",
                "Token bucket: 4, 2, 1, 3, 2, 1 – leaky bucket: 7, 0, 0, 5, 0, 1",
                "Token bucket: 4, 2, 1, 3, 2, 1 – leaky bucket: 2, 2, 2, 2, 2, 2"],
    "answer": 3,
    "why": "Token bucket: tikk 1 sender 4 (kø 3), tikk 2 sender 2 (kø 1), tikk 3 har 2 tokens men bare 1 pakke, så 1 token blir igjen; tikk 4 har 1 + 2 = 3 tokens og sender 3 av de 5 nye, tikk 5 sender 2 og tikk 6 sender 1. Leaky bucket sender jevnt 2 per tikk så lenge køen ikke er tom. Token bucket tillater altså bursts opp til bøttestørrelsen og sparer ubrukte tokens, mens leaky bucket fjerner bursts. 4, 2, 1, 2, 2, 2 glemmer det sparte tokenet.",
})
Q.append({
    "points": 3, "topic": "multimedia", "calc": False,
    "blocks": [{"t": "b", "text": "En videokonferanseapplikasjon ber QoS-manageren om 8 Mbit/s og 25 bilder per sekund, men bare 5 Mbit/s er ledig. Hva skjer, etter modellen for QoS-forhandling og adgangskontroll (admission control) i L11?"}],
    "options": ["QoS-manageren forhandler om redusert ressurstilgang med applikasjonen; blir de enige, reserveres ressursene i en ressurskontrakt og applikasjonen får starte, ellers får den ikke starte",
                "Applikasjonen starter med best effort, og QoS-manageren reduserer kvaliteten underveis med strømtilpasning (stream adaptation)",
                "Adgangskontrollen avviser alltid forespørselen, og applikasjonen må prøve igjen senere med de samme kravene",
                "QoS-manageren tar ressurser fra applikasjoner som allerede kjører, slik at den nye applikasjonen får hele 8 Mbit/s"],
    "answer": 0,
    "why": "QoS-manageren vurderer kravene mot ledige ressurser. Er de tilstrekkelige, reserveres de; hvis ikke, forhandles det om redusert ressurstilgang, og ved enighet får applikasjonen en ressurskontrakt og kan starte, ellers får den ikke starte. Strømtilpasning er alternativet når man ikke har QoS-garantier, og å ta ressurser fra kjørende applikasjoner ville bryte deres kontrakter.",
})
Q.append({
    "tag": "buffer", "points": 4, "topic": "multimedia", "calc": True,
    "blocks": [{"t": "b", "text": f"En videostrøm har konstant bithastighet {BUF_MBIT} Mbit/s. Nettverksforsinkelsen for en pakke varierer mellom {BUF_DMIN} ms og {BUF_DMAX} ms. Mottakeren spiller av hver pakke en fast tid D etter at den ble sendt, og D velges så liten som mulig uten at noen pakke kommer for sent. Hvor stor er D, og hvor mye bufferplass trenger mottakeren minst for data som har ankommet, men ennå ikke er spilt av (1 kB = 1000 byte)?"}],
    "options": [f"D = {BUF_DMAX - BUF_DMIN} ms og minst 90 kB",
                f"D = {BUF_DMAX} ms og minst 90 kB",
                f"D = {BUF_DMAX} ms og minst 105 kB",
                f"D = {BUF_DMAX} ms og minst 720 kB"],
    "answer": 1,
    "why": f"D må dekke den største forsinkelsen, altså {BUF_DMAX} ms regnet fra sending. En pakke med minst forsinkelse ankommer {BUF_DMIN} ms etter sending og må vente {BUF_DMAX - BUF_DMIN} ms i bufferen, så bufferen må romme {BUF_DMAX - BUF_DMIN} ms med data: {BUF_MBIT} Mbit/s · {(BUF_DMAX - BUF_DMIN) / 1000} s = {BUF_MBIT * (BUF_DMAX - BUF_DMIN)} kbit = 90 kB. {BUF_DMAX - BUF_DMIN} ms er bare jitteren, 105 kB regner med hele {BUF_DMAX} ms, og 720 er kilobit, ikke kilobyte.",
})

EXAM = {
    "id": "ekstra-blandet",
    "title": "Ekstra: Wellington, Chalmers, CMU og Uppsala",
    "kind": "Ekstra øvingssett: nye oppgaver på temaene i eksamener fra Wellington (NWEN 401), Chalmers (TDA596), CMU (15-440) og Uppsala (ikke en ekte eksamen)",
    "minutes": 240,
    "source": "VUW NWEN 401 2011, Chalmers TDA596 des. 2010, CMU 15-440 2011, Uppsala DS 2009",
    "external": True,
    "questions": Q,
}
