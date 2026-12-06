"""Øvingseksamen 3 (IN5020). Format and rules: scripts/exams.py. Figures: scripts/excal.py.

Every calculation question keeps its scenario as data below; scenes() draws the figures from
that data and computed() recomputes each answer from it.
"""
import itertools
from excal import Scene, GRAY, RED, BLUE, INK

# ---------------------------------------------------------------- scenario data

YS = {"p1": 80, "p2": 190, "p3": 300}

# Q9: Lamport clocks. Event -> (process, x). Messages: (send event, receive event).
LAM_EVENTS = {"a": ("p1", 100), "b": ("p1", 260), "c": ("p1", 430), "d": ("p1", 620),
              "e": ("p2", 190), "f": ("p2", 320), "g": ("p2", 370), "h": ("p2", 560),
              "i": ("p3", 130), "j": ("p3", 420), "k": ("p3", 520), "l": ("p3", 700)}
LAM_MSGS = [("a", "e"), ("f", "j"), ("g", "c"), ("d", "l")]
LAM_LABEL = {"e": "below", "f": "above", "g": "below", "h": "above"}   # p2 label placement
LAM_TARGET, LAM_OTHER = "k", "b"

# Q10: vector clocks.
VC_EVENTS = {"a": ("p1", 80), "b": ("p1", 420), "c": ("p1", 540), "d": ("p1", 690),
             "e": ("p2", 110), "f": ("p2", 190), "g": ("p2", 270), "h": ("p2", 650),
             "i": ("p3", 200), "j": ("p3", 430), "k": ("p3", 580)}
VC_MSGS = [("a", "f"), ("i", "b"), ("g", "j"), ("c", "h")]
VC_LABEL = {"e": "above", "f": "below", "g": "above", "h": "below"}
VC_PAIRS = [("a", "j"), ("i", "h"), ("b", "g"), ("e", "k")]   # option order

# Q5: byte order. Big-endian sender, two 16-bit unsigned fields.
BYTE_FIELDS = [("port", 2049), ("kode", 80)]

# Q12: mutual exclusion message counts.
MUTEX_N, RING_HOPS = 7, 4

# Q14: sequential consistency (program order per client).
SC_HISTORY = {"P1": [("enq", "q", "a"), ("enq", "q", "b")],
              "P2": [("deq", "q", "b"), ("write", "r", 5)],
              "P3": [("read", "r", 5), ("deq", "q", "a")]}

# Q21: push gossip, t = 2, f = 2. Node -> (targets in 1st round after infection, targets in 2nd round).
GOSSIP_T = 2
GOSSIP_TARGETS = {"A": (("B", "C"), ("B", "E")), "B": (("D", "A"), ("C", "F")),
                  "C": (("E", "B"), ("D", "A")), "D": (("C", "F"), ("B", "A")),
                  "E": (("A", "D"), ("F", "C")), "F": (("E", "B"), ("D", "C")),
                  "G": (("H", "A"), ("B", "C")), "H": (("G", "A"), ("E", "F"))}
GOSSIP_START = "A"

# Q24: Paxos promises received by proposer P2 with T = (6, 2). None = nothing accepted before.
PROMISE_T, PROMISE_WISH = (6, 2), "grønn"
PROMISES = {"A": ((2, 1), "rød"), "C": ((4, 3), "blå"), "D": None, "E": ((2, 1), "rød")}

# Q25: Paxos trace with a slow/crashed proposer. Deliveries in time order.
PX_ACCEPTORS = ["A", "B", "C"]
PX_WISH = {(3, 1): "x", (3, 2): "y"}
PX_TRACE = [(1, "prepare", (3, 1), "A"), (2, "prepare", (3, 1), "B"), (3, "prepare", (3, 1), "C"),
            (4, "accept", (3, 1), "A"), (5, "prepare", (3, 2), "B"), (6, "prepare", (3, 2), "C"),
            (7, "prepare", (3, 2), "A"), (8, "accept", (3, 1), "B"), (9, "accept", (3, 2), "C"),
            (10, "accept", (3, 1), "C"), (11, "accept", (3, 2), "A"), (12, "accept", (3, 2), "B")]

# Q26: 2PC, coordinator crashed. Participant states per scenario ("crashed" = unreachable, state unknown).
TPC = {"I": ["Ready", "Ready", "Aborted"], "II": ["Ready", "Ready", "crashed"],
       "III": ["Ready", "Committed", "Ready"], "IV": ["Ready", "Init", "Ready"]}
TPC_SHOW = {"Aborted": "Aborted (stemte No)", "crashed": "krasjet (tilstand ukjent)", "Init": "Init (har ikke fått CanCommit?)"}

# Q27: leaky bucket.
LB_B, LB_R = 5, 2
LB_ARRIVALS = [6, 4, 0, 1, 5, 0, 0, 0]

# Q28: admission control (Mbit/s).
AC_CAPACITY, AC_RESERVED = 100, [30, 25]
AC_REQUESTS = [("S1", 20, 10), ("S2", 15, 8), ("S3", 12, 6), ("S4", 5, 2)]


# ---------------------------------------------------------------- helpers

def _clocks(events, msgs, recv_plus_one=True):
    """Lamport and vector clocks for a space-time diagram (events processed per process in x order)."""
    procs = sorted({p for p, _ in events.values()})
    idx = {p: i for i, p in enumerate(procs)}
    order = {p: sorted((e for e in events if events[e][0] == p), key=lambda e: events[e][1]) for p in procs}
    recv_of = {r: s for s, r in msgs}
    for s, r in msgs:
        assert events[s][1] < events[r][1], (s, r)
    lam, vec = {}, {}
    lc = {p: 0 for p in procs}; vc = {p: [0] * len(procs) for p in procs}
    pos = {p: 0 for p in procs}
    while any(pos[p] < len(order[p]) for p in procs):
        progressed = False
        for p in procs:
            if pos[p] >= len(order[p]): continue
            e = order[p][pos[p]]
            if e in recv_of and recv_of[e] not in lam: continue
            if e in recv_of:
                s = recv_of[e]
                lc[p] = max(lc[p], lam[s]) + (1 if recv_plus_one else 0)
                vc[p] = [max(x, y) for x, y in zip(vc[p], vec[s])]
                vc[p][idx[p]] += 1
            else:
                lc[p] += 1
                vc[p][idx[p]] += 1
            lam[e], vec[e] = lc[p], list(vc[p])
            pos[p] += 1; progressed = True
        assert progressed, "deadlock in diagram"
    return lam, vec


def _hb(vec, x, y):
    return all(a <= b for a, b in zip(vec[x], vec[y])) and vec[x] != vec[y]


def _ts(t):
    return "{%d,%d}" % t


def _q(n):
    return EXAM["questions"][n - 1]


def _match(n, text):
    opts = _q(n)["options"]
    hits = [i for i, o in enumerate(opts) if o == text]
    assert len(hits) == 1, (n, text, opts)
    return hits[0]


# ---------------------------------------------------------------- calculations

def calc_byte_order():
    be = b"".join(v.to_bytes(2, "big") for _, v in BYTE_FIELDS)
    vals = [int.from_bytes(be[i:i + 2], "little") for i in range(0, len(be), 2)]
    fmt = lambda v: f"{v:,}".replace(",", " ")
    return " og ".join(f"{name} = {fmt(v)}" for (name, _), v in zip(BYTE_FIELDS, vals))


def calc_lamport():
    lam, vec = _clocks(LAM_EVENTS, LAM_MSGS)
    lam_wrong, _ = _clocks(LAM_EVENTS, LAM_MSGS, recv_plus_one=False)
    assert lam_wrong[LAM_TARGET] != lam[LAM_TARGET]
    x, y = LAM_OTHER, LAM_TARGET
    assert lam[x] < lam[y]
    if _hb(vec, x, y): rel = f"{x} → {y}, fordi C({x}) < C({y})"
    else: rel = f"{x} og {y} er samtidige ({x} || {y}), selv om C({x}) < C({y})"
    return f"C({y}) = {lam[y]}; {rel}"


def calc_vector():
    _, vec = _clocks(VC_EVENTS, VC_MSGS)
    conc = [(x, y) for x, y in VC_PAIRS if not _hb(vec, x, y) and not _hb(vec, y, x)]
    assert len(conc) == 1, conc
    return f"{conc[0][0]} og {conc[0][1]}"


def calc_mutex():
    central = 2 + 1                     # request + grant, release
    ring = RING_HOPS + 1                # token travels to p, then p passes it on
    ra = 2 * (MUTEX_N - 1) + 0          # n-1 requests + n-1 replies; nobody queued at exit
    return f"(i) {central}, (ii) {ring}, (iii) {ra}"


def calc_sequential():
    procs = list(SC_HISTORY)
    ops = [(p, i) for p in procs for i in range(len(SC_HISTORY[p]))]

    def legal(seq):
        q, r = [], 0
        for p, i in seq:
            kind, _, v = SC_HISTORY[p][i]
            if kind == "enq": q.append(v)
            elif kind == "deq":
                if not q or q.pop(0) != v: return False
            elif kind == "write": r = v
            elif kind == "read" and r != v: return False
        return True

    for perm in itertools.permutations(ops):
        seen = {p: -1 for p in procs}; ok = True
        for p, i in perm:
            if i != seen[p] + 1: ok = False; break
            seen[p] = i
        if ok and legal(perm): return True
    return False


def calc_gossip():
    infected_round = {GOSSIP_START: 0}
    rnd, last_new = 0, 0
    while True:
        rnd += 1
        senders = [n for n, r0 in infected_round.items() if 1 <= rnd - r0 <= GOSSIP_T]
        if not senders: break
        new = {t for n in senders for t in GOSSIP_TARGETS[n][rnd - infected_round[n] - 1] if t not in infected_round}
        for t in new: infected_round[t] = rnd
        if new: last_new = rnd
    never = sorted(set(GOSSIP_TARGETS) - set(infected_round))
    assert never
    return f"{' og '.join(never)}; siste nye node infiseres i runde {last_new}"


def calc_promise():
    reported = [p for p in PROMISES.values() if p]
    value = max(reported)[1] if reported else PROMISE_WISH     # highest {N,id}: compare N, then id
    opts = _q(24)["options"]
    hits = [i for i, o in enumerate(opts) if o.split(",")[0].split(" ")[0] == value]
    assert len(hits) == 1, hits
    return hits[0]


def calc_paxos_trace():
    seen = {a: [] for a in PX_ACCEPTORS}            # every timestamp received
    promised = {a: None for a in PX_ACCEPTORS}
    accepted = {a: None for a in PX_ACCEPTORS}      # (T, value)
    promises = {}                                   # proposer T -> list of reported accepted proposals
    ignored = []
    for _, kind, t, a in PX_TRACE:
        if kind == "prepare":
            if any(t <= s for s in seen[a]): ignored.append((kind, t, a))
            else:
                promised[a] = t
                promises.setdefault(t, []).append(accepted[a])
        else:
            rep = [p for p in promises.get(t, []) if p]
            value = max(rep)[1] if rep else PX_WISH[t]
            if promised[a] is not None and promised[a] > t: ignored.append((kind, t, a))
            else: accepted[a] = (t, value)
        seen[a].append(t)
    assert all(k == "accept" and t == (3, 1) for k, t, _ in ignored), ignored
    names = [a for _, _, a in ignored]
    vals = {}
    for a in PX_ACCEPTORS:
        if accepted[a]: vals.setdefault(accepted[a], []).append(a)
    chosen = [tv[1] for tv, acc in vals.items() if len(acc) > len(PX_ACCEPTORS) // 2]
    assert len(chosen) == 1
    if len(names) == len(PX_ACCEPTORS): part = "Alle tre Accept({3,1}) ignoreres"
    elif len(names) == 1: part = f"Bare Accept({{3,1}}) til {names[0]} ignoreres"
    else: part = f"Accept({{3,1}}) til {' og '.join(names)} ignoreres"
    return f"{part}; {chosen[0]} velges"


def calc_2pc():
    out = []
    for name, states in TPC.items():
        alive = [s for s in states if s != "crashed"]
        if "Committed" in alive: res = "commit"
        elif any(s in ("Init", "Aborted") for s in alive): res = "abort"   # coordinator cannot have decided commit
        else: res = "blokkert"                                              # everyone reachable is uncertain
        out.append(f"{name} {res}")
    return ", ".join(out)


def calc_leaky():
    q = dropped = last = 0
    for tick, n in enumerate(LB_ARRIVALS, 1):
        fit = min(n, LB_B - q); dropped += n - fit; q += fit
        out = min(LB_R, q); q -= out
        if out: last = tick
    assert q == 0
    word = "pakke" if dropped == 1 else "pakker"
    return f"{dropped} {word} droppes; den siste pakken sendes i tick {last}"


def calc_admission():
    free = AC_CAPACITY - sum(AC_RESERVED)
    res, all_full = [], True
    for s, want, minimum in AC_REQUESTS:
        if want <= free: free -= want; res.append(f"{s} {want}")
        elif free >= minimum: res.append(f"{s} {free}"); free = 0; all_full = False
        else: res.append(f"{s} avvist"); all_full = False
    return "Alle fire får ønsket rate" if all_full else ", ".join(res)


# ---------------------------------------------------------------- figures

def _diagram(events, msgs, labels):
    s = Scene()
    for p, y in YS.items():
        s.text(40, y - 12, p, 18)
        s.line(75, y, 735, y, color=GRAY)
    for e, (p, x) in events.items():
        y = YS[p]
        s.dot(x, y)
        where = "above" if p == "p1" else "below" if p == "p3" else labels[e]
        s.text(x, y - 36 if where == "above" else y + 12, e, 20, BLUE)
    for snd, rcv in msgs:
        (ps, xs), (pr, xr) = events[snd], events[rcv]
        s.arrow(xs, YS[ps], xr, YS[pr], color=RED)
    return s


def scenes():
    return {"P3-q9": _diagram(LAM_EVENTS, LAM_MSGS, LAM_LABEL),
            "P3-q10": _diagram(VC_EVENTS, VC_MSGS, VC_LABEL)}


def computed():
    return {
        5: _match(5, calc_byte_order()),
        9: _match(9, calc_lamport()),
        10: _match(10, calc_vector()),
        12: _match(12, calc_mutex()),
        14: 0 if calc_sequential() else 1,
        21: _match(21, calc_gossip()),
        24: calc_promise(),
        25: _match(25, calc_paxos_trace()),
        26: _match(26, calc_2pc()),
        27: _match(27, calc_leaky()),
        28: _match(28, calc_admission()),
    }


# ---------------------------------------------------------------- the exam

def _b(t): return {"t": "b", "text": t}
def _p(t): return {"t": "p", "text": t}


QUESTIONS = [
    # 1 ---------------------------------------------------------------- L01
    {"points": 3, "topic": "intro", "calc": False,
     "blocks": [_b("En nettbank lar nettleseren sjekke at kontonummer og beløp har gyldig format før skjemaet sendes, "
                   "i stedet for å spørre serveren for hvert felt. Kontooversikten hentes med asynkrone kall mens brukeren "
                   "fortsetter å fylle ut skjemaet. Hvilken skaleringsteknikk (scaling technique) er dette først og fremst et eksempel på?")],
     "options": ["Replikering (replication), fordi deler av tjenesten kopieres ut til hver klient",
                 "Distribusjon (sharding), fordi skjemaet deles opp i mindre deler som behandles hver for seg",
                 "Skjuling av kommunikasjonsforsinkelse (hiding communication latencies)",
                 "Konsistent hashing (consistent hashing), fordi forespørslene fordeles jevnt på serverne"],
     "answer": 2,
     "why": "Å unngå å vente på svar fra fjerne tjenester, ved å redusere antall fjernkall (validering lokalt) og bruke asynkron "
            "kommunikasjon, er nettopp det kurset kaller å skjule kommunikasjonsforsinkelse. Replikering betyr å lage kopier av data "
            "eller tjenester, og distribusjon/sharding betyr å dele en ressurs (som DNS-navnerommet) i deler spredt over systemet. "
            "Konsistent hashing er en måte å fordele data jevnt ved sharding, ikke det som skjer her."},

    # 2 ---------------------------------------------------------------- L02
    {"points": 3, "topic": "system-models", "calc": False,
     "blocks": [_b("Tre hendelser observeres i et distribuert system. Hvilken klassifisering etter feilmodellen (failure model) er riktig?"),
                {"t": "ol", "items": [["(1)", "Prosess p fullfører send(m), men m blir aldri lagt i p sin utgående meldingsbuffer."],
                                      ["(2)", "En melding kommer frem med endret innhold som mottakeren ikke oppdager, og den behandles som gyldig."],
                                      ["(3)", "I et synkront system bruker en melding 4 s på kanalen, selv om den oppgitte øvre grensen er 1 s."]]}],
     "options": ["(1) kanal-omission (channel omission), (2) vilkårlig (arbitrary) feil, (3) tidsfeil (timing failure)",
                 "(1) send-omission, (2) vilkårlig (arbitrary) feil, (3) tidsfeil (timing failure)",
                 "(1) send-omission, (2) omission-feil, (3) krasj (crash)",
                 "(1) krasj (crash), (2) vilkårlig feil, (3) kanal-omission"],
     "answer": 1,
     "why": "Send-omission er når prosessen fullfører send, men meldingen aldri havner i den utgående bufferen; kanal-omission er når "
            "meldingen ligger i den utgående bufferen men aldri når den innkommende. Et uoppdaget, endret innhold er en vilkårlig "
            "(bysantinsk) feil; den blir først en omission-feil hvis f.eks. en sjekksum avslører og forkaster meldingen. At en melding "
            "bruker lengre tid enn den oppgitte grensen i et synkront system, er en tidsfeil (performance failure på kanalen), ikke krasj eller omission."},

    # 3 ---------------------------------------------------------------- L02
    {"points": 3, "topic": "system-models", "calc": False,
     "blocks": [_b("Hvilken påstand om den asynkrone interaksjonsmodellen (asynchronous system model) er riktig?")],
     "options": ["Det finnes ingen grenser for utføringstid, meldingsforsinkelse eller klokkedrift, så en krasjet prosess kan ikke skilles fra en treg",
                 "Tidsfeil (timing failures) er den viktigste feilklassen i asynkrone systemer, fordi meldinger der ofte bruker lengre tid enn forventet",
                 "Prosessene i et asynkront system har ingen lokale klokker, så hendelser kan bare ordnes med logiske klokker",
                 "Internett er et typisk synkront system, fordi TCP garanterer at meldinger leveres innen en kjent øvre tidsgrense"],
     "answer": 0,
     "why": "I den asynkrone modellen er det ingen øvre grenser for utføringstid, overføringstid eller klokkedrift, og derfor kan et tidsavbrudd "
            "(timeout) ikke skille en krasjet prosess fra en treg. Tidsfeil er bare definert i synkrone systemer, der det finnes grenser å bryte. "
            "Prosessene har lokale klokker, men driften er ubegrenset. Internett er et asynkront system; TCP gir pålitelighet, ikke tidsgarantier."},

    # 4 ---------------------------------------------------------------- L03
    {"points": 3, "topic": "object-based", "calc": False,
     "blocks": [_b("En klient kaller den fjerne prosedyren add(i, j) via RPC. Hvilken påstand om stubbene (stubs) og IDL er riktig?")],
     "options": ["Serverstubben velger hvilken av flere servere som skal utføre kallet, og IDL-en beskriver hvordan add er implementert på serveren",
                 "Klientstubben utfører add lokalt hvis serveren ikke svarer, og IDL-en brukes under kjøring for å slå opp serverens adresse",
                 "Stubbene må skrives for hånd for hver prosedyre, fordi en IDL bare beskriver datatyper og ikke operasjoner",
                 "Klientstubben pakker i og j i en melding (marshalling), serverstubben pakker dem ut og kaller add; begge kan genereres fra IDL-en"],
     "answer": 3,
     "why": "Klientstubben gjør det lokale kallet om til en melding ved å pakke parameterne, og serverstubben pakker dem ut og gjør et vanlig lokalt "
            "kall til add, slik at verken klient eller server merker nettverket. Stubbene for ulike prosedyrer skiller seg bare i grensesnittet, og "
            "derfor kan de genereres fra en IDL-beskrivelse av operasjonene og parameterne. IDL beskriver grensesnittet, ikke implementasjonen eller "
            "adressen, og stubben utfører aldri prosedyren selv."},

    # 5 ---------------------------------------------------------------- L03 (calc, sample-question style)
    {"points": 3, "topic": "object-based", "calc": True,
     "blocks": [_b("En server på en big-endian-maskin (SPARC) sender to 16-bits heltall uten fortegn, port = 2 049 og kode = 80, i den rekkefølgen. "
                   "Meldingen inneholder derfor byte-ene [08 01 00 50] (heksadesimalt). En klient på en little-endian-maskin (Intel) leser hvert "
                   "16-bits felt rett fra meldingen uten noen konvertering. Hvilke verdier får klienten?")],
     "options": ["port = 264 og kode = 20 480",
                 "port = 2 049 og kode = 80",
                 "port = 20 480 og kode = 264",
                 "port = 264 og kode = 80"],
     "answer": 0,
     "why": "Little-endian-maskinen tolker den første byten i hvert felt som den minst signifikante: [08 01] blir 0x0108 = 264 og [00 50] blir "
            "0x5000 = 80 · 256 = 20 480. Begge feltene påvirkes, så '264 og 80' er feil, og verdiene blir ikke uendret uten konvertering. "
            "'20 480 og 264' får man bare hvis man snur hele den fire byte lange meldingen og dermed også bytter om feltene."},

    # 6 ---------------------------------------------------------------- L03
    {"points": 4, "topic": "object-based", "calc": False,
     "blocks": [_b("Se på Java RMI-grensesnittet under. Account er et fjerngrensesnitt (extends Remote), og klientens Account-objekt er eksportert. "
                   "Receipt er en vanlig klasse som implementerer Serializable. Serverens transfer kaller acc.deposit(100) og r.setStatus(\"OK\"). "
                   "Etter kallet skriver klienten ut saldoen på sitt eget Account-objekt og statusen på sitt eget Receipt-objekt. Hva ser klienten?"),
                {"t": "code", "text": "public interface Bank extends Remote {\n    void transfer(Account acc, Receipt r) throws RemoteException;\n}"}],
     "options": ["Begge endringene er synlige, fordi alle parametere i Java RMI overføres ved referanse (call by reference)",
                 "Innskuddet er synlig, men statusen er uendret: acc sendes som fjernreferanse, mens r kopieres (call by value)",
                 "Statusen er synlig, men innskuddet er uendret: r sendes som referanse, mens acc kopieres til serveren",
                 "Ingen av endringene er synlige, fordi alle parametere i Java RMI overføres som kopier (call by value)"],
     "answer": 1,
     "why": "I Java RMI overføres fjernobjekter ved referanse (en fjernobjektreferanse), mens ikke-fjerne objekter serialiseres og overføres som "
            "kopier. deposit på acc blir dermed et fjernkall tilbake til klientens objekt, mens setStatus bare endrer serverens kopi av r. "
            "Påstandene om at alt går ved referanse eller alt ved verdi overser denne forskjellen, og det tredje alternativet har rollene byttet om."},

    # 7 ---------------------------------------------------------------- L04
    {"points": 3, "topic": "components-web", "calc": False,
     "blocks": [_b("I komponentbasert mellomvare som EJB kjører komponentene i en container i en applikasjonstjener. "
                   "Hvilken av følgende er IKKE en oppgave containeren tar seg av?")],
     "options": ["Livssyklushåndtering: å opprette, aktivere og fjerne komponentinstanser ved behov",
                 "Å starte og avslutte transaksjoner rundt metodekall, styrt av annotasjoner som @TransactionAttribute",
                 "Å implementere komponentens forretningslogikk, for eksempel prisberegningen i en nettbutikk",
                 "Sikkerhet, for eksempel å sjekke at den som kaller har lov til å bruke en bestemt metode"],
     "answer": 2,
     "why": "Containeren er implisitt mellomvare: den håndterer de ikke-funksjonelle sidene som livssyklus, persistens, transaksjoner og sikkerhet, "
            "slik at utvikleren bare trenger å fokusere på komponentlogikken. Forretningslogikken skriver utvikleren selv i komponenten. "
            "De tre andre alternativene er nettopp tjenester containeren tilbyr gjennom kontraktene mellom komponent og plattform."},

    # 8 ---------------------------------------------------------------- L04
    {"points": 3, "topic": "components-web", "calc": False,
     "blocks": [_b("Hvilken påstand sammenligner SOAP-baserte og RESTful web services riktig?")],
     "options": ["REST krever at serveren holder på klientens sesjonstilstand mellom forespørslene, mens SOAP-tjenester alltid er tilstandsløse",
                 "SOAP-meldinger kan bare transporteres over HTTP, mens REST kan bruke en hvilken som helst transport, som SMTP eller TCP direkte",
                 "Både SOAP og REST krever XML i alle meldinger, men REST bruker et enklere XML-skjema enn SOAP-konvolutten",
                 "REST bruker faste HTTP-metoder på ressurser med URI-er; SOAP pakker meldinger i en XML-konvolutt og beskriver operasjonene i WSDL"],
     "answer": 3,
     "why": "REST bygger på tilstandsløs, cachebar klient-tjener-kommunikasjon der ressurser identifiseres med URI-er og manipuleres med de vanlige "
            "HTTP-metodene. SOAP legger hver forespørsel og respons i en XML-konvolutt (envelope, header, body) og beskriver operasjonene i WSDL, "
            "noe som gjør det tyngre på båndbredde. REST er tilstandsløs (ikke omvendt), SOAP kan også gå over f.eks. SMTP, og REST krever ikke XML."},

    # 9 ---------------------------------------------------------------- L05 (calc)
    {"points": 4, "topic": "time-coordination", "calc": True,
     "blocks": [_b("Figuren viser tre prosesser som bruker Lamport-klokker. Alle klokker starter på 0. Før hver intern hendelse og hver sending "
                   "øker prosessen klokken med 1; en melding bærer avsenderens klokkeverdi, og ved mottak settes C := max(C, t) + 1. "
                   "Hva er C(k), og hva kan vi si om hendelsene b og k?"),
                {"t": "svg", "scene": "P3-q9"}],
     "options": ["C(k) = 5; b → k, fordi C(b) < C(k)",
                 "C(k) = 5; b og k er samtidige (b || k), selv om C(b) < C(k)",
                 "C(k) = 4; b og k er samtidige (b || k), selv om C(b) < C(k)",
                 "C(k) = 4; b → k, fordi C(b) < C(k)"],
     "answer": 1,
     "why": "a = 1, e = max(0, 1) + 1 = 2, f = 3 sendes med 3, og p3 har i = 1, så j = max(1, 3) + 1 = 4 og k = 5, mens b = 2 på p1. "
            "Det finnes ingen kjede av prosessrekkefølge og meldinger fra b til k (k avhenger bare av a via e, f og j), så b og k er samtidige. "
            "Lamport-klokker gir bare x → y ⇒ C(x) < C(y), ikke omvendt, så C(b) = 2 < C(k) = 5 beviser ingenting. C(k) = 4 får man hvis man glemmer +1 ved mottak."},

    # 10 --------------------------------------------------------------- L05 (calc)
    {"points": 4, "topic": "time-coordination", "calc": True,
     "blocks": [_b("Figuren viser tre prosesser som bruker vektorklokker (vector clocks). Hvilket par hendelser er samtidige (concurrent)?"),
                {"t": "svg", "scene": "P3-q10"}],
     "options": ["a og j", "i og h", "b og g", "e og k"],
     "answer": 2,
     "why": "Vektorklokkene blir a = (1,0,0), e = (0,1,0), f = (1,2,0), g = (1,3,0), i = (0,0,1), b = (2,0,1), j = (1,3,2), c = (3,0,1), "
            "k = (1,3,3) og h = (3,4,1). b = (2,0,1) og g = (1,3,0) er ikke ordnet i noen retning, så b || g, selv om b ligger til høyre for g i figuren. "
            "De andre parene er kausalt ordnet: a → f → g → j, i → b → c → h og e → f → g → j → k."},

    # 11 --------------------------------------------------------------- L05
    {"points": 3, "topic": "time-coordination", "calc": False,
     "blocks": [_b("En konsensusprotokoll for inndataverdiene 0 og 1 har denne regelen: hver prosess venter på verdiene fra alle de andre, men har den "
                   "ikke hørt fra alle innen 5 sekunder, bestemmer (decide) den seg for 1. I en kjøring feiler ingen prosesser, og alle starter med 0. "
                   "Én melding blir forsinket, så én prosess bestemmer 1 mens resten bestemmer 0. Hvilke egenskaper ved konsensus er brutt i denne kjøringen?")],
     "options": ["Bare terminering (termination)",
                 "Bare enighet (agreement)",
                 "Både enighet (agreement) og integritet (integrity/validity)",
                 "Ingen, fordi alle prosessene faktisk tok en beslutning"],
     "answer": 2,
     "why": "Enighet krever at ingen to feilfrie prosesser bestemmer forskjellige verdier, og her bestemmer noen 0 og én 1. Integritet "
            "(validity, non-triviality) krever at hvis alle feilfrie prosesser starter med samme verdi v, så er v den eneste mulige beslutningen; "
            "alle startet med 0, men én bestemte 1. Terminering er oppfylt, fordi alle bestemte seg, men det er ikke nok til at protokollen er korrekt."},

    # 12 --------------------------------------------------------------- L05 (calc)
    {"points": 3, "topic": "time-coordination", "calc": True,
     "blocks": [_b("Et system har N = 7 prosesser og ingen nettverksstøtte for multicast. Prosess p vil inn i den kritiske seksjonen (CS) én gang, "
                   "og ingen andre prosesser vil inn i mellomtiden. Hvor mange meldinger trengs totalt for at p skal gå inn i og ut av CS med "
                   "(i) sentral server, (ii) ring der tokenet er 4 hopp unna p når p ønsker tilgang (å sende tokenet videre ved utgang teller som én melding), og (iii) Ricart–Agrawala?")],
     "options": ["(i) 3, (ii) 5, (iii) 12",
                 "(i) 2, (ii) 4, (iii) 12",
                 "(i) 3, (ii) 5, (iii) 7",
                 "(i) 3, (ii) 7, (iii) 14"],
     "answer": 0,
     "why": "Sentral server: request og grant for å gå inn, release for å gå ut, til sammen 3. Ring: tokenet bruker 4 meldinger for å nå p, og når p går ut, "
            "sender den tokenet videre til naboen, til sammen 5. Ricart–Agrawala uten multicast: N − 1 = 6 forespørsler og 6 svar, altså 2(N − 1) = 12, og "
            "ingen meldinger ved utgang når ingen står i kø. '2, 4, 12' teller bare inngangen, og 7 (= N) gjelder Ricart–Agrawala med multicast-støtte."},

    # 13 --------------------------------------------------------------- L05
    {"points": 3, "topic": "time-coordination", "calc": False,
     "blocks": [_b("Tre prosesser bruker Ricart–Agrawala. p2 er inne i den kritiske seksjonen (tilstand HELD), og p3 er i tilstand RELEASED. "
                   "Nå multicaster p1 en forespørsel om å gå inn. Hva gjør p2 og p3 når de mottar forespørselen?")],
     "options": ["Både p2 og p3 svarer p1 med en gang, men p1 må likevel vente til p2 sender en egen release-melding",
                 "p2 legger forespørselen i kø og svarer først når den går ut av CS; p3 svarer med en gang",
                 "p2 svarer med en gang; p3 legger forespørselen i kø fordi den selv ikke er i CS",
                 "Både p2 og p3 legger forespørselen i kø til p2 har gått ut av CS"],
     "answer": 1,
     "why": "En prosess som er i tilstand HELD (eller WANTED med lavere tidsstempel) legger innkommende forespørsler i kø uten å svare, og svarer alle i køen "
            "når den går ut av CS. En prosess i RELEASED svarer straks. p1 kommer derfor inn når den har fått svar fra både p3 (straks) og p2 (ved utgang). "
            "Algoritmen har ingen egen release-melding utover disse svarene, og en prosess i RELEASED har ingen grunn til å holde igjen svaret."},

    # 14 --------------------------------------------------------------- L06
    {"points": 4, "topic": "replication", "calc": False,
     "blocks": [_b("Tre klienter bruker et replikert køobjekt q (FIFO: først inn, først ut; tomt ved start) og et replikert register r (startverdi 0). "
                   "Tabellen viser operasjonene på hver klient i programrekkefølge. Er kjøringen sekvensielt konsistent (sequentially consistent)?"),
                {"t": "table", "rows": [["P1", "P2", "P3"],
                                        ["enq(q, a)", "deq(q) → b", "read(r) → 5"],
                                        ["enq(q, b)", "write(r, 5)", "deq(q) → a"]]}],
     "options": ["Ja, fordi P3s deq(q) → a kan plasseres før P2s deq(q) → b i en linearisering av kjøringen",
                 "Nei: read(r) → 5 tvinger deq(q) → a til å komme etter deq(q) → b, og det bryter FIFO-semantikken",
                 "Ja, fordi hver klient for seg ser en rekkefølge som stemmer med objektenes spesifikasjon",
                 "Nei, fordi to klienter tar ut elementer fra samme kø, og det er aldri sekvensielt konsistent"],
     "answer": 1,
     "why": "Sekvensiell konsistens krever én linearisering som respekterer hver klients programrekkefølge og spesifikasjonen til hvert objekt. "
            "P2 tar ut b før den skriver 5, og P3 leser 5 før den tar ut a, så deq → b må komme før deq → a. Men a ble satt inn før b, så en FIFO-kø "
            "må gi ut a først; ingen linearisering finnes. Å flytte P3s deq først bryter P3s programrekkefølge, og at hver klient isolert ser noe lovlig er ikke nok."},

    # 15 --------------------------------------------------------------- L06
    {"points": 3, "topic": "replication", "calc": False,
     "blocks": [_b("En replikert ordretjeneste stempler hver oppdatering med serverens lokale klokke og trekker et tilfeldig ordrenummer, "
                   "så operasjonene er ikke deterministiske. Hvilket replikeringsskjema passer best, og hvorfor?")],
     "options": ["Passiv replikering (primary-backup), fordi bare primæren utfører operasjonene og deler den nye tilstanden med backupene",
                 "Aktiv replikering, fordi alle replikaene utfører de samme operasjonene i samme rekkefølge og derfor ender i samme tilstand",
                 "Aktiv replikering, fordi den gir umiddelbar fail-over og derfor tåler at operasjonene gir ulike resultater",
                 "Ingen av dem, fordi både aktiv og passiv replikering krever at operasjonene er deterministiske"],
     "answer": 0,
     "why": "Aktiv replikering (replicated state machine) lar alle replikaer utføre de samme oppdateringene i samme rekkefølge, og det gir bare lik "
            "tilstand hvis operasjonene er deterministiske; her ville replikaene fått ulike tidsstempler og ordrenumre. Passiv replikering lar "
            "primæren utføre alle oppdateringene og propagere resultatet, og kan derfor implementeres uten deterministiske operasjoner."},

    # 16 --------------------------------------------------------------- L06
    {"points": 3, "topic": "replication", "calc": False,
     "blocks": [_b("Prosess p multicaster først m1 og deretter m2 til gruppen. m1 går tapt på vei til q, og q leverer (delivers) m2, men aldri m1. "
                   "Bruk kursets definisjoner av upålitelig og pålitelig ordnet levering. Hvilken påstand er riktig for q?")],
     "options": ["Både upålitelig og pålitelig FIFO-levering er brutt",
                 "Upålitelig FIFO-levering er oppfylt, men pålitelig FIFO-levering er brutt",
                 "Pålitelig FIFO-levering er oppfylt, men upålitelig FIFO-levering er brutt",
                 "Både upålitelig og pålitelig FIFO-levering er oppfylt, fordi m2 ble levert i riktig rekkefølge"],
     "answer": 1,
     "why": "Upålitelig ordnet levering sier bare at hvis en prosess leverer både m1 og m2, så leveres m2 etter m1; q leverte aldri m1, så kravet er oppfylt. "
            "Pålitelig ordnet levering sier at hvis en prosess leverer m2, må den allerede ha levert m1, og det er brutt. Pålitelig er altså den sterkeste "
            "varianten, så den kan ikke være oppfylt når den svakere er brutt."},

    # 17 --------------------------------------------------------------- L07
    {"points": 3, "topic": "mobile-ubicomp", "calc": False,
     "blocks": [_b("En museumsguide-app på mobilen har fire funksjoner. Hvilken av dem er et eksempel på kontekstbevissthet (context awareness) slik kurset definerer det?")],
     "options": ["Appen lagrer brukerens favorittverk i skyen, slik at de er tilgjengelige på alle brukerens enheter",
                 "Appen lar brukeren velge språk og skriftstørrelse manuelt i innstillingsmenyen",
                 "Appen laster ned hele kartet over museet første gang den startes, slik at den virker uten nett",
                 "Appen oppdager via en BLE-beacon hvilket rom brukeren er i, og viser informasjon om verkene der"],
     "answer": 3,
     "why": "Kontekst er et aspekt ved de fysiske omstendighetene til en person, et sted eller en ting som er relevant for systemets atferd, og et "
            "kontekstbevisst system registrerer (sanser) dette og lar det styre atferden. Rommet brukeren står i, oppdaget via en sensor, er slik kontekst. "
            "Skylagring, manuelle innstillinger og forhåndsnedlasting sanser ingenting om omgivelsene."},

    # 18 --------------------------------------------------------------- L07
    {"points": 3, "topic": "mobile-ubicomp", "calc": False,
     "blocks": [_b("I flyktige systemer (volatile systems) skal enheter som aldri har møttes før kunne samarbeide spontant. "
                   "Hvilken tilnærming til interoperabilitet anbefales i kurset?")],
     "options": ["Å begrense grensesnittene til å være syntaktisk like for flest mulig komponenter, slik HTTP-metodene er",
                 "Å tilpasse grensesnittene til hverandre (interface adaptation) hver gang to nye enheter møtes for første gang",
                 "Å la hver enhet laste ned en stub generert fra en CORBA-IDL før kommunikasjonen kan starte",
                 "Å forhåndskonfigurere alle enhetene med adressene og grensesnittene til hverandre før de tas i bruk"],
     "answer": 0,
     "why": "Kurset nevner to veier: tilpasse grensesnitt til hverandre, som er vanskelig, eller begrense grensesnittene til å være identiske i syntaks "
            "over en stor klasse komponenter, som Unix-pipes (read, write) og HTTP-metodene (GET, POST, ...). Den siste anbefales. "
            "Forhåndskonfigurasjon strider mot spontan samhandling, og CORBA-stubber forutsetter at grensesnittet er kjent på forhånd."},

    # 19 --------------------------------------------------------------- L08
    {"points": 3, "topic": "comm-paradigms", "calc": False,
     "blocks": [_b("Et varslingssystem for aksjekurser bruker publish/subscribe. Hvilken påstand om topic-basert og innholdsbasert (content-based) pub/sub er riktig?")],
     "options": ["Med hierarkiske emner (topics) kan en abonnent i topic-basert pub/sub uttrykke filtre som 'pris > 500 og aksje = XYZ'",
                 "Innholdsbasert pub/sub krever at utgiveren (publisher) kjenner abonnentene, mens topic-basert gir full frakobling",
                 "Innholdsbasert pub/sub er mer uttrykksfull (predikater over hendelsens attributter), men filtrering og ruting blir dyrere",
                 "Topic-basert pub/sub kan ikke brukes med flere meglere (brokers), fordi alle emner må lagres på én sentral server"],
     "answer": 2,
     "why": "I innholdsbasert pub/sub er et abonnement et predikat over attributtene i hendelsen (f.eks. pris > 500), noe som er mer uttrykksfullt enn "
            "å velge emner, men hver hendelse må da filtreres mot predikatene i ruterne/meglerne. Selv hierarkiske emner gir bare valg av emne, ikke vilkår "
            "på verdier. Begge variantene er deklarative og frakoblet, og begge kan distribueres over flere meglere."},

    # 20 --------------------------------------------------------------- L08
    {"points": 3, "topic": "comm-paradigms", "calc": False,
     "blocks": [_b("Et multicast-overlay brukes i et system der noder stadig kommer og går og lenker av og til blir overbelastet. "
                   "Hvilken påstand om overlay-basert multicast er riktig?")],
     "options": ["Et rektangulært gitter-overlay som følger den fysiske topologien, gir alltid korte rutestier",
                 "Small-world-fenomenet betyr at hver node må ha lenker til minst halvparten av de andre nodene for at stiene skal bli korte",
                 "Et multicast-tre er det mest robuste overlayet ved feil, fordi hver melding følger nøyaktig én sti",
                 "Noder og lenker overvåkes (feil, lenkekvalitet, last), og overlayet bygges om inkrementelt ved join, leave og feil"],
     "answer": 3,
     "why": "Overlay-basert multicast organiserer mottakerne i en logisk graf, overvåker lenker og noder, og rekonstruerer overlayet inkrementelt ved "
            "join, leave, overbelastning og feil. Treet er den mest effektive strukturen, men svært sårbart for feil, så robusthet er feil begrunnelse. "
            "Et gitter som følger den fysiske topologien gir lange stier, og small-world-fenomenet sier at én tilfeldig lenke per node er nok til å gjøre dem korte."},

    # 21 --------------------------------------------------------------- L08 (calc)
    {"points": 4, "topic": "comm-paradigms", "calc": True,
     "blocks": [_b("Push-basert epidemisk spredning med infeksjonsperiode t = 2 og fan-out f = 2 brukes i et system med åtte noder A–H. "
                   "Tabellen viser hvilke to noder hver node sender til i sin første og andre runde etter at den ble infisert (de 'tilfeldige' valgene er "
                   "bestemt på forhånd). A er infisert før runde 1 og sender i runde 1 og 2. En node som infiseres i runde k, sender i runde k + 1 og k + 2 "
                   "og blir deretter fjernet (removed). Hvilke noder mottar aldri meldingen, og i hvilken runde infiseres den siste nye noden?"),
                {"t": "table", "rows": [["Node", "1. runde etter infeksjon", "2. runde etter infeksjon"]] +
                 [[n, ", ".join(r1), ", ".join(r2)] for n, (r1, r2) in GOSSIP_TARGETS.items()]}],
     "options": ["Ingen; alle åtte noder er infisert etter runde 3",
                 "G og H; siste nye node infiseres i runde 3",
                 "G og H; siste nye node infiseres i runde 5",
                 "H; siste nye node infiseres i runde 4"],
     "answer": 1,
     "why": "Runde 1: A → B, C; runde 2: E (fra A) og D (fra B) er nye; runde 3: F (fra B og D) er den siste nye noden, og i runde 4–5 sender D, E og F "
            "bare til noder som allerede er infisert. Ingen infisert node har G eller H blant målene sine, så de får aldri meldingen: epidemisk "
            "spredning gir bare en sannsynlighetsgaranti (bimodal oppførsel), ikke garantert levering. Runde 5 er siste runde det sendes, "
            "ikke siste runde en ny node infiseres."},

    # 22 --------------------------------------------------------------- L09
    {"points": 3, "topic": "p2p", "calc": False,
     "blocks": [_b("I Napster ble musikkfilene lagret på brukernes egne maskiner og overført direkte mellom dem, mens søk gikk via en indeks på "
                   "servere som Napster drev. Hvilken av de karakteristiske egenskapene til P2P-systemer var Napster IKKE i samsvar med?")],
     "options": ["Hver deltaker bidrar med egne ressurser, som lagring og båndbredde, til systemet",
                 "Systemet er ikke avhengig av en sentral enhet for administrasjon (selvorganiserende)",
                 "Prosessene og nodene har uforutsigbar tilgjengelighet (brukere kobler seg av og på)",
                 "Nodene kommuniserer direkte med hverandre når selve dataene overføres"],
     "answer": 1,
     "why": "Napsters indeks lå på servere som Napster administrerte, så systemet sluttet å virke da serverne ble stengt; det bryter kravet om at et "
            "P2P-system ikke skal avhenge av en sentral enhet for administrasjon. Brukerne bidro faktisk med lagring og båndbredde, de kom og gikk "
            "uforutsigbart, og filoverføringen skjedde direkte mellom dem."},

    # 23 --------------------------------------------------------------- L09
    {"points": 3, "topic": "p2p", "calc": False,
     "blocks": [_b("I Pastry får hver node og hvert objekt en 128-bits GUID beregnet med en sikker hashfunksjon, f.eks. av nodens offentlige nøkkel "
                   "eller objektets navn. Hva er hovedgrunnen til dette?")],
     "options": ["GUID-ene blir jevnt fordelt i GUID-rommet og i praksis unike, slik at objekter og rutelast spres jevnt over nodene",
                 "Hashen gir noder som er nær hverandre i nettverket numerisk nære GUID-er, slik at hver rute blir så kort som mulig",
                 "Hashen gjør det mulig å finne objekter med delvise søk på navn, omtrent som søk i Gnutella",
                 "GUID-en koder nodens IP-adresse, slik at meldinger kan sendes direkte til målet uten ruting"],
     "answer": 0,
     "why": "En sikker hashfunksjon gir GUID-er som er tilfeldig og jevnt spredt i det store GUID-rommet, så det er svært usannsynlig med kollisjoner, "
            "og hver node får ansvar for omtrent like mange objekter. Hashen sier ingenting om nettverksnærhet (Pastry bruker egne heuristikker for det), "
            "støtter ikke delvise søk, og GUID-en er ikke en IP-adresse, så ruting gjennom overlayet trengs fortsatt."},

    # 24 --------------------------------------------------------------- L10 (calc, sample-question style)
    {"points": 4, "topic": "paxos-transactions", "calc": True,
     "blocks": [_b("Fem akseptorer A–E kjører Basic Paxos. Proposer P2 ønsker verdien grønn og sender Prepare med tidsstempel T = {6,2} "
                   "(tidsstempler {N,id} sammenlignes først på N, deretter på id). P2 får Promise fra A, C, D og E, mens B ikke har svart. "
                   "Promise-meldingene inneholder det akseptoren tidligere har akseptert. Hvilken verdi må P2 sende i Accept-forespørselen?"),
                {"t": "table", "rows": [["Akseptor", "Promise({6,2}) inneholder"]] +
                 [[a, "ingen tidligere aksept (null)" if p is None else f"akseptert ({_ts(p[0])}, {p[1]})"] for a, p in PROMISES.items()]}],
     "options": ["rød, fordi flest av Promise-meldingene rapporterer den",
                 "grønn (P2s eget ønske), fordi ingen verdi er akseptert av et flertall av akseptorene",
                 "blå, fordi den hører til det rapporterte forslaget med høyest tidsstempel",
                 "rød, fordi den ble akseptert først, med tidsstempel {2,1}"],
     "answer": 2,
     "why": "Hvis minst én Promise inneholder en tidligere akseptert verdi, må proposeren velge verdien i Promise-meldingen med høyest tidsstempel. "
            "{4,3} > {2,1}, så P2 må sende Accept({6,2}, blå). Antallet akseptorer som rapporterer en verdi spiller ingen rolle, og hvilket forslag som "
            "kom først er irrelevant. P2 kan bare bruke sitt eget ønske hvis ingen av Promise-meldingene rapporterer en tidligere aksept."},

    # 25 --------------------------------------------------------------- L10 (calc)
    {"points": 4, "topic": "paxos-transactions", "calc": True,
     "blocks": [_b("Tre akseptorer A, B og C kjører Basic Paxos med lærebokreglene: en Prepare ignoreres hvis T ≤ et tidsstempel akseptoren har mottatt "
                   "tidligere, og en Accept godtas hvis og bare hvis akseptoren ikke har gitt Promise til en Prepare med høyere tidsstempel. "
                   "{N,id} sammenlignes først på N, deretter på id. P1 (ønsker x) sender Prepare({3,1}), får Promise fra alle tre, sender Accept({3,1}, x) "
                   "og krasjer; Accept-meldingene er trege. P2 (ønsker y) sender Prepare({3,2}) og sender Accept({3,2}, v) når den har Promise fra alle tre, "
                   "med v valgt etter Paxos-regelen. Tabellen viser når meldingene kommer frem. Hvilke Accept-meldinger ignoreres, og hvilken verdi blir valgt?"),
                {"t": "table", "rows": [["Tid", "Melding", "Kommer frem til"]] +
                 [[str(t), f"Prepare({_ts(T)})" if k == "prepare" else f"Accept({_ts(T)}, {'x' if T == (3, 1) else 'v'})", a]
                  for t, k, T, a in PX_TRACE]}],
     "options": ["Bare Accept({3,1}) til C ignoreres; x velges",
                 "Accept({3,1}) til B og C ignoreres; y velges",
                 "Alle tre Accept({3,1}) ignoreres; y velges",
                 "Accept({3,1}) til B og C ignoreres; x velges"],
     "answer": 3,
     "why": "A godtar Accept({3,1}, x) ved tid 4, fordi den da bare har lovet {3,1}. Ved tid 7 gir A Promise({3,2}) som rapporterer ({3,1}, x), "
            "så P2 må bruke v = x. B og C har lovet {3,2} > {3,1} før P1s Accept når frem (tid 8 og 10), så de ignorerer den. Alle tre godtar så "
            "Accept({3,2}, x), og x velges; y får man bare hvis man overser at A allerede hadde akseptert x."},

    # 26 --------------------------------------------------------------- L10 (calc, sample-question style)
    {"points": 4, "topic": "paxos-transactions", "calc": True,
     "blocks": [_b("I fire ulike kjøringer av 2PC med deltakerne P1, P2 og P3 krasjer koordinatoren, og den kommer ikke tilbake på en stund. "
                   "De overlevende deltakerne kan kontakte hverandre og spørre om tilstanden. Hva blir utfallet for de overlevende i hver kjøring: "
                   "kan de trygt avgjøre transaksjonen (commit eller abort), eller er de blokkert til koordinatoren er tilbake?"),
                {"t": "table", "rows": [["Kjøring", "P1", "P2", "P3"]] +
                 [[k] + [TPC_SHOW.get(x, x) for x in v] for k, v in TPC.items()]}],
     "options": ["I abort, II blokkert, III commit, IV abort",
                 "I abort, II blokkert, III commit, IV blokkert",
                 "I blokkert, II blokkert, III commit, IV abort",
                 "I abort, II abort, III commit, IV abort"],
     "answer": 0,
     "why": "En deltaker i Ready har stemt Yes og kan bare avgjøre hvis en annen vet mer: i I har P3 stemt No og i IV har P2 ikke stemt ennå, så "
            "koordinatoren kan ikke ha valgt commit, og det er trygt å abortere; i III har P2 committed, så beslutningen var commit. "
            "I II er alle som svarer i Ready, og P3 kan ha fått DoCommit eller AbortTransaction før den krasjet, så de overlevende er blokkert. "
            "Å abortere i II er ikke trygt, og en ny koordinator hjelper ikke, fordi den heller ikke kjenner den gamles beslutning."},

    # 27 --------------------------------------------------------------- L11 (calc)
    {"points": 4, "topic": "multimedia", "calc": True,
     "blocks": [_b("En avsender glatter ut en strøm med leaky bucket. Bøtta (køen) rommer b = 5 pakker, og r = 2 pakker sendes ut per tick. "
                   "I hver tick kommer først ankomstene: pakker som ikke får plass i køen, droppes. Deretter sendes inntil r pakker fra køen. "
                   "Køen er tom før tick 1. Hvor mange pakker droppes til sammen, og i hvilken tick sendes den siste pakken?"),
                {"t": "table", "rows": [["Tick"] + [str(i) for i in range(1, len(LB_ARRIVALS) + 1)],
                                        ["Ankomster"] + [str(n) for n in LB_ARRIVALS]]}],
     "options": ["0 pakker droppes; den siste pakken sendes i tick 8",
                 "3 pakker droppes; den siste pakken sendes i tick 8",
                 "3 pakker droppes; den siste pakken sendes i tick 7",
                 "1 pakke droppes; den siste pakken sendes i tick 7"],
     "answer": 2,
     "why": "Tick 1: 1 droppes, kø 3 etter sending; tick 2: 2 droppes, kø 3; tick 3: kø 1; tick 4: kø 0; tick 5: alle 5 får plass, kø 3; "
            "tick 6: kø 1; tick 7: den siste pakken sendes. Altså 3 droppet og siste pakke i tick 7. Uten grense på køen ville ingen blitt droppet "
            "og 16 pakker tatt 8 ticks, og sender man før ankomstene i hver tick, forskyves sendingen én tick."},

    # 28 --------------------------------------------------------------- L11 (calc)
    {"points": 4, "topic": "multimedia", "calc": True,
     "blocks": [_b("En QoS-manager styrer en lenke på 100 Mbit/s og bruker pessimistisk reservasjon (reserverte rater regnes som fullt brukt). "
                   "Strømmer som allerede er tatt inn har reservert 30 og 25 Mbit/s. Fire nye forespørsler behandles i rekkefølgen S1–S4. Regel: "
                   "får ønsket rate plass, reserveres den. Ellers forhandles det (QoS negotiation) om all gjenværende kapasitet, og strømmen tas inn "
                   "med den hvis den er minst strømmens minimum; ellers avvises strømmen. Hva blir resultatet (rater i Mbit/s)?"),
                {"t": "table", "rows": [["Strøm", "Ønsket rate", "Minste akseptable rate"]] +
                 [[s, str(w), str(m)] for s, w, m in AC_REQUESTS]}],
     "options": ["Alle fire får ønsket rate",
                 "S1 20, S2 15, S3 avvist, S4 5",
                 "S1 20, S2 15, S3 6, S4 4",
                 "S1 20, S2 15, S3 10, S4 avvist"],
     "answer": 3,
     "why": "Ledig kapasitet er 100 − 30 − 25 = 45; S1 får 20 (25 igjen) og S2 får 15 (10 igjen). S3 ønsker 12, som ikke får plass, men de 10 som er igjen er "
            "over minimum 6, så S3 tas inn med 10 etter forhandling. Da er ingenting igjen, og S4 avvises. 'Alle fire' glemmer de eksisterende reservasjonene, "
            "'S3 avvist' hopper over forhandlingen, og 'S3 6' gir S3 bare minimum i stedet for all gjenværende kapasitet slik regelen sier."},

    # 29 --------------------------------------------------------------- L12
    {"points": 3, "topic": "web-cloud-iot", "calc": False,
     "blocks": [_b("En web-proxy får en forespørsel om et dokument den ikke har i cachen. Hvilken beskrivelse skiller hierarkisk og kooperativ proxy-caching riktig?")],
     "options": ["Hierarkisk: proxyen spør alle nabo-proxyene samtidig. Kooperativ: forespørselen går alltid rett til webserveren",
                 "Kooperativ caching krever mest lagringsplass i proxyene på de høyeste nivåene, mens hierarkisk caching sprer lagringen jevnt",
                 "Hierarkisk: spør proxyen på nivået over. Kooperativ: spør nabo-proxyene. Har ingen dokumentet, går den til webserveren",
                 "De to kan ikke kombineres, fordi en proxy enten må ha en forelder-proxy eller nabo-proxyer, men ikke begge"],
     "answer": 2,
     "why": "Ved hierarkisk caching sendes en cache-miss videre til neste nivå, som sjekker sin egen cache og eventuelt spør videre oppover før webserveren "
            "kontaktes; proxyene på høyere nivå trenger derfor mye lagringsplass. Ved kooperativ caching spør proxyen nabo-proxyene og går til webserveren "
            "hvis ingen har dokumentet. Kurset sier eksplisitt at kooperativ caching kan kombineres med hierarkiske cacher."},

    # 30 --------------------------------------------------------------- L12
    {"points": 3, "topic": "web-cloud-iot", "calc": False,
     "blocks": [_b("I den logiske designen av et IoT-system (Bahga & Madisetti) inngår blant annet ressurs (resource), kontrolltjeneste (controller service), "
                   "webtjeneste (web service) og analysekomponent. En jordfuktighetsnode i et drivhus kjører en tjeneste som sender målingene videre til "
                   "webtjenesten og tar imot kommandoer fra appen om å slå vanningen av og på. Hvilken komponent er denne tjenesten?")],
     "options": ["Ressursen (resource)",
                 "Webtjenesten (web service)",
                 "Analysekomponenten (analysis component)",
                 "Kontrolltjenesten (controller service)"],
     "answer": 3,
     "why": "Kontrolltjenesten kjører på enheten, sender data fra enheten til webtjenesten og tar imot kommandoer fra applikasjonen for å styre enheten. "
            "Ressursen er programvaren på enheten som leser sensoren eller styrer aktuatoren direkte, webtjenesten er bindeleddet mellom enhet, "
            "applikasjon, database og analyse, og analysekomponenten analyserer IoT-data og lager resultater."},
]

EXAM = {"id": "practice-3", "title": "Øvingseksamen 3",
        "kind": "Øvingseksamen laget for drillen (ikke en ekte eksamen)", "minutes": 240,
        "questions": QUESTIONS}
