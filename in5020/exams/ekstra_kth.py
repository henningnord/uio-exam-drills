"""Ekstra øvingssett for IN5020: nye oppgaver på temaene i KTH ID2201 sin spørsmålsbank.

Ingen spørsmål er kopiert; kildene er bare brukt for å se hvilke begreper som testes. Hver regneoppgave
har scenarioet sitt som data under, og computed() regner ut fasiten fra de samme dataene.
"""
from fractions import Fraction

# ---------------------------------------------------------------- scenario data
# Hendelser per prosess i lokal rekkefølge: (navn, art, melding, mottaker/avsender).

# Q11: Lamport-klokker og totalorden (likt tidsstempel: lavest prosessnummer først)
LAMPORT_EVENTS = {
    "P1": [("a", "send", "m1", "P2"), ("b", "local", None, None), ("c", "recv", "m3", "P3")],
    "P2": [("d", "local", None, None), ("e", "recv", "m1", "P1"), ("f", "send", "m2", "P3"), ("g", "local", None, None)],
    "P3": [("h", "local", None, None), ("i", "local", None, None), ("j", "recv", "m2", "P2"), ("k", "send", "m3", "P1")],
}
LAMPORT_POS = 8  # hvilken plass i totalordenen det spørres om

# Q12 og Q13: vektorklokker
VC_EVENTS = {
    "P1": [("a", "send", "m1", "P2"), ("b", "local", None, None), ("c", "recv", "m3", "P2"), ("d", "send", "m4", "P3")],
    "P2": [("e", "local", None, None), ("f", "recv", "m1", "P1"), ("g", "send", "m2", "P3"), ("h", "send", "m3", "P1"),
           ("i", "recv", "m5", "P3")],
    "P3": [("j", "recv", "m2", "P2"), ("k", "send", "m5", "P2"), ("l", "recv", "m4", "P1")],
}
VC_ASK = ("l", "i")
VC_PAIRS = [("a", "l"), ("e", "c"), ("j", "i"), ("b", "k")]

# Q14: konsistent snitt. Kjøringen gir vektorklokkene i tabellen; hvert snitt er antall hendelser med fra P1, P2, P3.
CUT_EVENTS = {
    "P1": [("p", "send", "x", "P2"), ("q", "local", None, None), ("r", "recv", "z", "P3"), ("s", "send", "w", "P2")],
    "P2": [("t", "recv", "x", "P1"), ("u", "send", "y", "P3"), ("v", "local", None, None), ("w2", "recv", "w", "P1")],
    "P3": [("x3", "local", None, None), ("y3", "recv", "y", "P2"), ("z3", "send", "z", "P1")],
}
CUT_OPTIONS = [(2, 3, 3), (2, 1, 2), (3, 3, 2), (3, 4, 3)]

# Q16: bully-valg. Prosessene 1..N, N har krasjet, DETECT oppdager det.
BULLY_N, BULLY_DETECT = 7, 3

# Q19: tilgjengelighet med n replikaer, hver nede med sannsynlighet p, uavhengig
AVAIL_P, AVAIL_TARGET = Fraction(8, 100), Fraction(9999, 10000)

# Q21: FIFO-levering. Allerede levert t.o.m. FIFO_DELIVERED fra avsenderen; sekvensnumre i ankomstrekkefølge.
FIFO_DELIVERED, FIFO_ARRIVALS, FIFO_ASK = 3, [5, 7, 4, 8, 6], 7

# Q22: kausal levering hos P3 (Coulouris CO-multicast; V[j] = antall meldinger fra p_j som er levert)
CO_SELF, CO_V = 2, (1, 2, 3)
CO_HOLD = [("m1", 0, (2, 3, 3)), ("m3", 0, (4, 3, 3)), ("m4", 1, (2, 4, 3)), ("m2", 1, (1, 3, 2))]  # (navn, avsender, V_m), ankomstrekkefølge


# ---------------------------------------------------------------- calculations

def _clocks(events, kind):
    """Lamport (kind='lc') or vector (kind='vc') timestamps for per-process event lists (LC1/LC2, VC1-VC4)."""
    procs = sorted(events)
    idx = {p: i for i, p in enumerate(procs)}
    sent, clock = {}, {}
    local = {p: ([0] * len(procs) if kind == "vc" else 0) for p in procs}
    pos = {p: 0 for p in procs}
    while any(pos[p] < len(events[p]) for p in procs):
        progressed = False
        for p in procs:
            if pos[p] >= len(events[p]): continue
            name, art, msg, other = events[p][pos[p]]
            if art == "recv" and msg not in sent: continue
            if kind == "vc":
                v = local[p][:]
                if art == "recv": v = [max(x, y) for x, y in zip(v, sent[msg])]
                v[idx[p]] += 1
                v = tuple(v)
            else:
                v = max(local[p], sent[msg]) if art == "recv" else local[p]
                v += 1
            if art == "send": sent[msg] = v
            clock[name] = v
            local[p] = list(v) if kind == "vc" else v
            pos[p] += 1
            progressed = True
        assert progressed, "deadlock in event table"
    return clock


def _pct(x, d): return f"{float(x):.{d}f}".replace(".", ",")


def _vc_text(v): return "(" + ",".join(map(str, v)) + ")"


def _lamport_order():
    lc = _clocks(LAMPORT_EVENTS, "lc")
    proc = {e[0]: p for p, evs in LAMPORT_EVENTS.items() for e in evs}
    return sorted(lc, key=lambda e: (lc[e], int(proc[e][1:]))), lc


def _concurrent(u, v): return not all(x <= y for x, y in zip(u, v)) and not all(y <= x for x, y in zip(u, v))


def _cut_hist():
    vc = _clocks(CUT_EVENTS, "vc")
    return [[vc[e[0]] for e in CUT_EVENTS[p]] for p in sorted(CUT_EVENTS)]


def _cut_front(c):
    h = _cut_hist()
    return [h[i][k - 1] for i, k in enumerate(c)]


def _consistent(front): return all(front[i][j] <= front[j][j] for i in range(3) for j in range(3))


def _cut_text(c): return ", ".join(f"P{i + 1}: {_vc_text(v)}" for i, v in enumerate(_cut_front(c)))


def _bully():
    """Message counts for the bully algorithm as in L05, no further failures, each process starts at most one election."""
    alive_starters = range(BULLY_DETECT, BULLY_N)          # detector and every live process above it start one election
    elections = sum(BULLY_N - j for j in alive_starters)   # to every higher id, the crashed one included
    answers = sum(BULLY_N - 1 - j for j in alive_starters)  # every election message to a live process is answered
    coordinator = BULLY_N - 2                               # new coordinator N-1 informs all lower ids
    return elections, answers, coordinator


def _avail_n():
    return next(n for n in range(1, 50) if 1 - AVAIL_P ** n >= AVAIL_TARGET)


def _fifo():
    nxt, hold, maxhold, when = FIFO_DELIVERED + 1, set(), 0, None
    for a in FIFO_ARRIVALS:
        hold.add(a)
        while nxt in hold:
            hold.remove(nxt)
            if nxt == FIFO_ASK: when = a
            nxt += 1
        maxhold = max(maxhold, len(hold))
    return when, maxhold


def _causal():
    v, hold, out = list(CO_V), list(CO_HOLD), []
    for _, j, ts in CO_HOLD:  # feasibility: nobody has seen more P3 messages than P3 has sent
        assert ts[CO_SELF] <= CO_V[CO_SELF] and ts[j] >= 1
    progressed = True
    while progressed:
        progressed = False
        for m in hold:
            name, j, ts = m
            if ts[j] == v[j] + 1 and all(ts[k] <= v[k] for k in range(3) if k != j):
                out.append(name); v[j] += 1; hold.remove(m); progressed = True
                break
    return out, [m[0] for m in hold]


def _match(qno, text_or_pred):
    opts = EXAM["questions"][qno - 1]["options"]
    pred = text_or_pred if callable(text_or_pred) else (lambda o: o == text_or_pred)
    hits = [i for i, o in enumerate(opts) if pred(o)]
    assert len(hits) == 1, (qno, hits)
    return hits[0]


def computed():
    out = {}
    order, _ = _lamport_order()
    out[11] = _match(11, order[LAMPORT_POS - 1])
    vc = _clocks(VC_EVENTS, "vc")
    out[12] = _match(12, f"{VC_ASK[0]} = {_vc_text(vc[VC_ASK[0]])} og {VC_ASK[1]} = {_vc_text(vc[VC_ASK[1]])}")
    conc = [f"{x} og {y}" for x, y in VC_PAIRS if _concurrent(vc[x], vc[y])]
    assert len(conc) == 1
    out[13] = _match(13, conc[0])
    good = [c for c in CUT_OPTIONS if _consistent(_cut_front(c))]
    assert len(good) == 1
    out[14] = _match(14, _cut_text(good[0]))
    out[16] = _match(16, str(sum(_bully())))
    out[19] = _match(19, f"n = {_avail_n()}")
    when, maxhold = _fifo()
    out[22] = _match(22, f"Melding {FIFO_ASK} leveres når melding {when} ankommer, og hold-back-køen har høyst {maxhold} meldinger")
    delivered, left = _causal()
    out[23] = _match(23, f"{', '.join(delivered)} leveres i denne rekkefølgen; {', '.join(left)} blir liggende i hold-back-køen")
    return out


def scenes():
    return {}


# ---------------------------------------------------------------- tables

def _event_text(e):
    name, art, msg, other = e
    if art == "send": return f"{name}: sender {msg} til {other}"
    if art == "recv": return f"{name}: mottar {msg}"
    return f"{name}: lokal hendelse"


def _event_rows(events):
    rows = [["Prosess", "Hendelser i lokal rekkefølge"]]
    for p in sorted(events):
        rows.append([p, "; ".join(_event_text(e) for e in events[p])])
    return rows


def _cut_rows():
    h = _cut_hist()
    rows = [["Prosess", "Vektorklokken etter hver hendelse, i lokal rekkefølge"]]
    for i, vs in enumerate(h):
        rows.append([f"P{i + 1}", ", ".join(_vc_text(v) for v in vs)])
    return rows


def _co_rows():
    return [["Melding (i ankomstrekkefølge)", "Avsender", "Vektortidsstempel V_m"]] + \
           [[n, f"P{j + 1}", _vc_text(ts)] for n, j, ts in CO_HOLD]


_TABLE_NOTE = "Bare den lokale rekkefølgen og meldingene betyr noe; hendelser på ulike prosesser står ikke på linje i tid."

Q = []

# ---- L01
Q.append({
    "points": 3, "topic": "intro", "calc": False,
    "blocks": [{"t": "b", "text": "En nettbutikk er delt på to maskiner: X håndterer handlekurven og kaller Y for å reservere varer. Midt i et kall mister Y strømmen. X kjører videre som normalt, men kallet blir hengende, og X kan ikke vite om Y bare er treg eller har krasjet. Hvilket kjennetegn ved distribuerte systemer er det denne situasjonen først og fremst viser?"}],
    "options": ["Heterogenitet: X og Y kan bruke ulik maskinvare og ulik byte-rekkefølge",
                "Manglende samtidighet: X og Y kan ikke utføre arbeid på samme tid",
                "Uavhengige (delvise) feil: én komponent kan feile mens resten fortsetter, og uten en kjent øvre grense for forsinkelser kan X ikke skille en treg Y fra en krasjet Y",
                "Manglende tilgangstransparens: X må bruke andre operasjoner mot Y enn mot lokale objekter"],
    "answer": 2,
    "why": "Et distribuert system kjennetegnes av samtidighet, ingen global klokke og uavhengige feil: én maskin kan feile mens de andre fortsetter, og i et asynkront system kan ikke de andre vite sikkert om den har feilet. Det er nettopp X sitt problem her. Heterogenitet og transparens er reelle utfordringer, men de forklarer ikke at kallet henger uten at X vet hvorfor, og X og Y kjører tvert imot samtidig.",
})
Q.append({
    "points": 3, "topic": "intro", "calc": False,
    "blocks": [
        {"t": "b", "text": "Hvilken form for distribusjonstransparens (distribution transparency) beskriver hver av de tre situasjonene best?"},
        {"t": "ol", "items": [["(i)", " Et program kaller konto.innskudd(200) med nøyaktig samme syntaks enten kontoobjektet ligger i samme prosess eller på en annen maskin."],
                              ["(ii)", " En bruker skriver ut til «laser-3» uten å vite hvilken bygning eller maskin skriveren er koblet til."],
                              ["(iii)", " Et regneark lagres i tre kopier på ulike servere, men brukeren ser og redigerer det som ett regneark."]]},
    ],
    "options": ["(i) tilgang (access), (ii) lokasjon (location), (iii) replikering (replication)",
                "(i) lokasjon, (ii) tilgang, (iii) replikering",
                "(i) tilgang, (ii) migrering (migration), (iii) samtidighet (concurrency)",
                "(i) lokasjon, (ii) lokasjon, (iii) feil (failure)"],
    "answer": 0,
    "why": "Tilgangstransparens betyr at lokale og fjerne ressurser brukes med de samme operasjonene (i). Lokasjonstransparens betyr at ressursen brukes uten å vite hvor den befinner seg, typisk via et lokasjonsuavhengig navn (ii). Replikeringstransparens skjuler at det finnes flere kopier (iii). Migrering handler om at en ressurs flyttes, samtidighet om deling mellom samtidige brukere, og feiltransparens om å skjule feil, og ingen av dem passer situasjonene.",
})

# ---- L02
Q.append({
    "points": 3, "topic": "system-models", "calc": False,
    "blocks": [{"t": "b", "text": "Et flerspillerspill har først én maskin som holder hele spilltilstanden og bare svarer på forespørsler fra spillerne; spillerne snakker aldri direkte med hverandre. I versjon 2 utveksler spillernes maskiner tilstand direkte, og hver maskin både sender forespørsler og betjener forespørsler fra de andre. Hvilken beskrivelse av endringen er riktig?"}],
    "options": ["Fra peer-to-peer til klient–tjener: én node får nå ansvaret for tilstanden",
                "Fra klient–tjener til peer-to-peer: alle noder har likeverdige roller og kan både ta initiativ og betjene andre",
                "Fra et asynkront til et synkront system: nå finnes det kjente grenser for meldingsforsinkelse",
                "Fra en fysisk modell til en fundamental modell: nå beskrives feil og forsinkelser i stedet for maskinvare"],
    "answer": 1,
    "why": "I klient–tjener-arkitekturen er tjeneren den som reagerer på forespørsler, mens klientene tar initiativet og bare kommuniserer med tjeneren. I peer-to-peer har alle noder samme rolle: hver node kan ta initiativ og samtidig tilby tjenester til de andre. Endringen sier ingenting om tidsgrenser (interaksjonsmodellen), og begge versjonene er arkitekturbeskrivelser, ikke fysiske eller fundamentale modeller.",
})
Q.append({
    "points": 3, "topic": "system-models", "calc": False,
    "blocks": [{"t": "b", "text": "En overvåkingstjeneste på Internett mottar et hjerteslag (heartbeat) fra hver node hvert sekund, og erklærer en node død hvis det går 5 sekunder uten hjerteslag. Hva kan denne feildetektoren garantere, når vi regner Internett som et asynkront system?"}],
    "options": ["Den er perfekt: en node som erklæres død, har alltid krasjet, fordi hjerteslagene sendes periodisk",
                "Den er perfekt hvis tidsavbruddet økes til 60 sekunder, fordi ingen forsinkelse på Internett varer så lenge",
                "Ingenting: tidsavbrudd kan ikke brukes i det hele tatt i et asynkront system",
                "Bare en mistanke (suspicion): en node som erklæres død, kan bare være treg, fordi det ikke finnes noen kjent øvre grense for forsinkelser; med kjente grenser (synkront system) kunne den vært nøyaktig"],
    "answer": 3,
    "why": "I et asynkront system kan både prosesssteg og meldinger ta vilkårlig lang tid, så fravær av hjerteslag i 5 sekunder beviser ikke krasj. Tidsavbrudd brukes likevel i praksis, men forelesningen påpeker at design basert på tidsgrenser som ikke kan garanteres, blir upålitelig. I et synkront system med kjente grenser kan man derimot bruke tidsavbrudd til sikker feildeteksjon. Å øke tidsavbruddet gjør feilaktige mistanker sjeldnere, men fjerner dem ikke, fordi det fortsatt ikke finnes noen garantert grense.",
})
Q.append({
    "points": 3, "topic": "system-models", "calc": False,
    "blocks": [
        {"t": "b", "text": "Hvilken feilklasse (failure class) hører hver situasjon til?"},
        {"t": "ol", "items": [["(i)", " En replikatjener får en minnefeil og svarer av og til med en saldo som er helt feil, men fortsetter ellers å kjøre."],
                              ["(ii)", " I et system der hver melding skal komme frem innen 100 ms, bruker en melding 300 ms, men kommer frem uskadd."]]},
    ],
    "options": ["(i) vilkårlig feil (arbitrary / Byzantine), (ii) tidsfeil (timing failure, performance)",
                "(i) utelatelsesfeil (omission), (ii) tidsfeil (timing failure, performance)",
                "(i) vilkårlig feil (arbitrary / Byzantine), (ii) kanalutelatelse (channel omission)",
                "(i) krasj (crash), (ii) klokkefeil (clock failure)"],
    "answer": 0,
    "why": "En prosess som sender feilaktige svar, viser vilkårlig (bysantinsk) oppførsel, ikke bare utelatelse eller krasj, siden den verken stopper eller bare unnlater å svare. Tidsfeil gjelder i synkrone systemer med kjente grenser; en melding som bruker lengre tid enn grensen, er en ytelsesfeil (performance failure) i kanalen. Kanalutelatelse betyr at meldingen aldri kommer frem, og klokkefeil gjelder en lokal klokke som driver mer enn grensen tillater.",
})

# ---- L03
Q.append({
    "points": 3, "topic": "object-based", "calc": False,
    "blocks": [{"t": "b", "text": "En C++-klient kaller et CORBA-objekt, og argumentene marshalles med CORBA CDR. En Java-klient sender et objekt med Java RMI, og objektet marshalles med Java-serialisering. Hvilket utsagn om de to eksterne datarepresentasjonene (external data representation) er riktig?"}],
    "options": ["Begge tar med fullstendig typeinformasjon for hvert felt, slik at mottakeren kan pakke ut dataene uten noen grensesnittbeskrivelse",
                "CDR krever at senderen alltid konverterer til big-endian, mens Java-serialisering bruker senderens egen byte-rekkefølge",
                "CDR sender verdiene uten typeinformasjon, fordi begge sider kjenner rekkefølgen og typene fra IDL-grensesnittet; Java-serialisering tar med informasjon om klassen (navn og versjon) i den serialiserte formen",
                "Java-serialisering kan bare sende primitive verdier; et objekt som refererer til andre objekter, kan ikke serialiseres"],
    "answer": 2,
    "why": "I CORBA CDR står ikke typen til et dataelement i meldingen; man antar at sender og mottaker har felles kunnskap om typene og rekkefølgen fra IDL-beskrivelsen. Java-serialisering skriver informasjon om klassen til hvert objekt (navn og versjonsnummer), og referanser til andre objekter serialiseres som handles slik at hele objektgrafen kommer med. CDR lar senderen bruke sin egen byte-rekkefølge og angi den i meldingen, så det er ikke CDR som krever big-endian.",
})
Q.append({
    "points": 3, "topic": "object-based", "calc": False,
    "blocks": [{"t": "b", "text": "En klient kaller overfør(fra, til, 500) via et RPC-system med at-most-once-semantikk. Etter flere forsøk gir mellomvaren opp og kaster et tidsavbruddsunntak (timeout exception) til applikasjonen. Hva vet klienten nå om overføringen?"}],
    "options": ["Den er garantert ikke utført, siden klienten aldri fikk noe svar",
                "Den er utført enten nøyaktig én gang eller ikke i det hele tatt",
                "Den kan være utført flere ganger, fordi forespørselen ble sendt flere ganger",
                "Den er garantert utført nøyaktig én gang, fordi serveren filtrerer bort duplikater"],
    "answer": 1,
    "why": "At-most-once betyr at prosedyren utføres høyst én gang: duplikater filtreres bort, men når klienten får en feil, kan den ikke vite om forespørselen kom frem og ble utført før svaret gikk tapt, eller om den aldri kom frem. Derfor er både «garantert ikke utført» og «garantert utført én gang» feil. Flere utførelser er bare mulig med at-least-once, der serveren utfører hver gjentatte forespørsel på nytt.",
})
Q.append({
    "points": 3, "topic": "object-based", "calc": False,
    "blocks": [{"t": "b", "text": "En tjeneste tilbys med at-least-once-semantikk: klienten sender forespørselen på nytt ved tidsavbrudd, og serveren utfører hver forespørsel den mottar, uten duplikatfiltrering. Hvilken operasjon gir samme resultat selv om den blir utført flere ganger?"}],
    "options": ["innskudd(konto, 100): legg 100 kr til saldoen",
                "leggTilLinje(logg, tekst): legg en ny linje til slutt i loggen",
                "nesteKønummer(): returner neste ledige kønummer og øk telleren",
                "settSaldo(konto, 500): sett saldoen til 500 kr"],
    "answer": 3,
    "why": "En idempotent operasjon har samme virkning om den utføres én eller flere ganger, og bare slike operasjoner er trygge med at-least-once. Å sette saldoen til 500 gir samme tilstand uansett hvor mange ganger det skjer. Innskudd, å legge til en linje og å øke en teller endrer tilstanden på nytt for hver utførelse, så en gjentatt forespørsel gir feil resultat.",
})
Q.append({
    "points": 4, "topic": "object-based", "calc": False,
    "blocks": [
        {"t": "b", "text": "Se på Java RMI-grensesnittene under. Account er et fjerngrensesnitt, og serveren eksporterer Account-objektene den oppretter. History er en vanlig klasse som implementerer Serializable. Klienten gjør (i) Account a = bank.open(\"Kari\"); a.deposit(50); og deretter (ii) History h = a.history(); h.clear(); Hva skjer i (i) og (ii)?"},
        {"t": "code", "text": "public interface Bank extends Remote {\n    Account open(String owner) throws RemoteException;\n}\npublic interface Account extends Remote {\n    void deposit(int amount) throws RemoteException;\n    History history() throws RemoteException;\n}"},
    ],
    "options": ["(i) deposit utføres på serverens Account-objekt via en proxy hos klienten; (ii) clear() tømmer bare klientens kopi, og historikken på serveren er uendret",
                "(i) deposit utføres på en lokal kopi av kontoen hos klienten; (ii) clear() tømmer også historikken på serveren",
                "(i) deposit utføres på serverens Account-objekt; (ii) clear() tømmer også historikken på serveren, fordi alle objekter overføres som referanser",
                "(i) deposit utføres på en lokal kopi av kontoen; (ii) clear() tømmer bare den lokale kopien, fordi alle objekter overføres som kopier"],
    "answer": 0,
    "why": "Java RMI overfører fjernobjekter som fjernobjektreferanser og alle andre (serialiserbare) objekter som kopier, både for parametere og returverdier. open returnerer derfor en referanse, og klienten får en proxy der deposit blir et fjernkall til serverens objekt. history returnerer et History-objekt som serialiseres og kopieres, så clear() endrer bare klientens kopi. Alternativene som sier at alt går som referanser eller alt som kopier, overser dette skillet.",
})

# ---- L05
Q.append({
    "points": 3, "topic": "time-coordination", "calc": False,
    "blocks": [{"t": "b", "text": "I en logg har hendelse x Lamport-tidsstempelet L(x) = 7, og hendelse y har L(y) = 12. x og y skjedde på ulike prosesser. Hva kan vi slutte sikkert?"}],
    "options": ["x skjedde før y (x → y)",
                "x og y er samtidige (x ∥ y)",
                "y kan ikke ha skjedd før x (y → x er umulig), men x og y kan godt være samtidige",
                "Ingenting, Lamport-tidsstempler sier ingenting om rekkefølgen av hendelser"],
    "answer": 2,
    "why": "Lamport-klokker oppfyller x → y ⇒ L(x) < L(y), men ikke det omvendte. Hvis y → x, måtte L(y) < L(x), og det stemmer ikke, så y → x er utelukket. Men L(x) < L(y) kan komme både av x → y og av at x og y er samtidige, så vi kan ikke slutte x → y, og heller ikke at de er samtidige. For å avgjøre det trengs vektorklokker.",
})
_lo, _lc = _lamport_order()
Q.append({
    "points": 4, "topic": "time-coordination", "calc": True,
    "blocks": [
        {"t": "b", "text": f"Tre prosesser bruker Lamport-klokker (alle starter på 0; +1 før hver hendelse; ved mottak først max av egen klokke og tidsstempelet i meldingen, så +1). Hendelsene skal ordnes totalt etter (Lamport-tidsstempel, prosessnummer), slik at ved likt tidsstempel kommer P1 før P2 før P3. Hvilken hendelse står på plass nummer {LAMPORT_POS} i denne totalordenen? {_TABLE_NOTE}"},
        {"t": "table", "rows": _event_rows(LAMPORT_EVENTS)},
    ],
    "options": ["j", "f", "k", "g"],
    "answer": 3,
    "why": "Klokkene blir a = 1, b = 2, c = 6 (max(2, 5) + 1) på P1; d = 1, e = 2, f = 3, g = 4 på P2; h = 1, i = 2, j = 4 (max(2, 3) + 1), k = 5 på P3. Totalordenen blir a, d, h, b, e, i, f, g, j, k, c, så plass 8 er g. g og j har begge tidsstempel 4, og g kommer først fordi P2 har lavere nummer enn P3; den som bryter likhet feil vei, får j. f (plass 7) og k (plass 10) kommer av å telle feil.",
})
Q.append({
    "points": 4, "topic": "time-coordination", "calc": True,
    "blocks": [
        {"t": "b", "text": f"Tre prosesser bruker vektorklokker (VC1–VC4 fra forelesningen: alle starter på (0,0,0), egen komponent økes med 1 før hver hendelse, og ved mottak tas komponentvis max med meldingens tidsstempel før økningen). Hva er vektortidsstempelet til hendelsene {VC_ASK[0]} og {VC_ASK[1]}? {_TABLE_NOTE}"},
        {"t": "table", "rows": _event_rows(VC_EVENTS)},
    ],
    "options": ["l = (4,4,3) og i = (1,5,0)",
                "l = (4,4,3) og i = (1,5,2)",
                "l = (4,3,3) og i = (1,5,2)",
                "l = (4,4,4) og i = (1,5,3)"],
    "answer": 1,
    "why": "P1: a = (1,0,0), b = (2,0,0), c = max(b, h) + 1 = (3,4,0), d = (4,4,0). P2: e = (0,1,0), f = (1,2,0), g = (1,3,0), h = (1,4,0). P3: j = max((0,0,0), g) + 1 = (1,3,1), k = (1,3,2), l = max(k, d) + 1 = (4,4,3). Til slutt i = max(h, k) + 1 = (1,5,2). (1,5,0) får man hvis man glemmer å ta max med tidsstempelet i m5, og (4,3,3) hvis man glemmer at d allerede kjenner P2 sin fjerde hendelse via m3.",
})
Q.append({
    "points": 4, "topic": "time-coordination", "calc": True,
    "blocks": [
        {"t": "b", "text": f"Se på den samme kjøringen som i forrige oppgave (gjentatt under). Hvilket av hendelsesparene er samtidige (concurrent), dvs. ingen av dem skjedde før den andre? {_TABLE_NOTE}"},
        {"t": "table", "rows": _event_rows(VC_EVENTS)},
    ],
    "options": ["a og l", "e og c", "b og k", "j og i"],
    "answer": 2,
    "why": "To hendelser er samtidige når ingen av vektortidsstemplene er ≤ det andre komponentvis. b = (2,0,0) og k = (1,3,2): b har større P1-komponent, k har større P2- og P3-komponent, så b ∥ k. a → l (a → f → g → j → k → l, og også via d), e → c (e → f → g → h → c via m3), og j → i (j → k → i via m5), så de tre andre parene er kausalt ordnet.",
})
_ch = _cut_hist()
Q.append({
    "points": 4, "topic": "time-coordination", "calc": True,
    "blocks": [
        {"t": "b", "text": "Tabellen viser hvordan vektorklokken utvikler seg på hver av tre prosesser i en kjøring (én verdi per hendelse, i lokal rekkefølge). Et snitt angis ved den siste hendelsen som er med fra hver prosess. Hvilket av snittene er konsistent (consistent cut)?"},
        {"t": "table", "rows": _cut_rows()},
    ],
    "options": [_cut_text(c) for c in CUT_OPTIONS],
    "answer": 0,
    "why": "Et snitt er konsistent hvis det for hver mottakshendelse i snittet også inneholder sendehendelsen, dvs. ingen prosess i snittet har sett flere hendelser fra P_j enn snittet tar med fra P_j: V_i[j] ≤ V_j[j]. Snittet (2,0,0), (1,3,0), (1,2,3) oppfyller dette. I snittet med (1,1,0) på P2 har P3 sett P2 sin andre hendelse (1,2,2). I snittet med (3,2,3) på P1 og (1,2,2) på P3 har P1 mottatt en melding P3 ikke har sendt i snittet. I snittet med (4,4,3) på P2 har P2 mottatt P1 sin fjerde hendelse, men P1 er bare med til (3,2,3).",
})
Q.append({
    "points": 3, "topic": "time-coordination", "calc": False,
    "blocks": [{"t": "b", "text": "Et overvåkingsverktøy tar et Chandy–Lamport-snapshot av et system og evaluerer et predikat på den registrerte globale tilstanden. Den registrerte tilstanden har kanskje aldri forekommet nøyaktig, men den er konsistent og nåbar fra starttilstanden, og den nåværende tilstanden er nåbar fra den. For hvilket predikat kan verktøyet slutte at hvis det er sant i snapshotet, så er det fortsatt sant nå?"}],
    "options": ["«Køen av ubehandlede forespørsler hos P3 er lengre enn 10»",
                "«Minst én melding er underveis i en kanal»",
                "«Variabelen x hos P1 er større enn variabelen y hos P2»",
                "«P1 og P2 venter på hverandre i en vranglås (deadlock)»"],
    "answer": 3,
    "why": "Et stabilt predikat (stable property) er et som forblir sant i alle tilstander som kan nås fra en tilstand der det er sant. En vranglås løser seg ikke opp av seg selv, så den er stabil, og siden nåtilstanden er nåbar fra snapshotet, gjelder den fortsatt. En kø kan bli kortere, en melding underveis kan bli mottatt, og x og y kan endres, så de tre andre predikatene er ikke stabile.",
})
_be, _ba, _bc = _bully()
Q.append({
    "points": 4, "topic": "time-coordination", "calc": True,
    "blocks": [{"t": "b", "text": f"Prosessene p1, …, p{BULLY_N} bruker bully-algoritmen fra forelesningen. Koordinatoren p{BULLY_N} har krasjet, og p{BULLY_DETECT} er den eneste som oppdager det og starter et valg. Anta at ingen andre prosesser feiler, at alle meldinger kommer frem i tide, at hver prosess starter høyst ett valg, og at hver prosess besvarer hver election-melding den får, også etter at den selv har startet et valg. election-meldinger sendes til alle prosesser med høyere ID, også den krasjede p{BULLY_N}, og telles med. Coordinator-meldingen sendes til alle prosesser med lavere ID enn den nye koordinatoren. Hvor mange meldinger (election + answer + coordinator) sendes totalt?"}],
    "options": [str(_be + _bc), str(_be + _ba + _bc), str(_be), str(_be + _ba + _bc + 2)],
    "answer": 1,
    "why": f"p3 sender election til p4–p7 (4). p4, p5 og p6 får election, svarer og starter hvert sitt valg: p4 sender 3, p5 sender 2 og p6 sender 1, totalt {_be} election-meldinger. Hver election-melding til en levende prosess besvares: p3 får 3 svar, p4 får 2 og p5 får 1, totalt {_ba} answer-meldinger. p6 får ikke svar fra p7, blir koordinator og sender coordinator til p1–p5 ({_bc}). Sum {_be} + {_ba} + {_bc} = {_be + _ba + _bc}. {_be} er bare election-meldingene, og {_be + _bc} glemmer answer-meldingene.",
})
Q.append({
    "points": 3, "topic": "time-coordination", "calc": False,
    "blocks": [{"t": "b", "text": "Et team skal velge valgalgoritme (election) for en klynge og sammenligner bully-algoritmen med ringalgoritmen fra forelesningen. Hvilket utsagn er riktig?"}],
    "options": ["Ringalgoritmen velger prosessen med lavest ID, mens bully-algoritmen velger den med høyest ID",
                "Bully-algoritmen sender alltid O(n) meldinger, mens ringalgoritmen i verste fall trenger O(n²)",
                "Bully-algoritmen bruker tidsavbrudd for å avgjøre at prosesser med høyere ID er døde, så den forutsetter i praksis kjente tidsgrenser; ringalgoritmen bruker færre meldinger enn bully-algoritmen i verste fall",
                "Ringalgoritmen tåler at prosesser krasjer midt i valget uten ekstra mekanismer, noe bully-algoritmen ikke gjør"],
    "answer": 2,
    "why": "Bully-algoritmen konkluderer med at høyere prosesser er døde når answer- eller coordinator-meldingen uteblir innen en tidsfrist, og det er bare pålitelig med kjente tidsgrenser (et synkront system). Forelesningen sier at ringalgoritmen er mer effektiv i antall meldinger: bully bruker O(n²) i verste fall, når prosessen med lavest ID oppdager feilen. Begge velger prosessen med høyest ID, og ringen må få ekstra mekanismer (f.eks. reparere ringen) for å tåle krasj.",
})
Q.append({
    "points": 3, "topic": "time-coordination", "calc": False,
    "blocks": [{"t": "b", "text": "I en implementasjon av Ricart–Agrawala sammenligner prosessene bare Lamport-tidsstempler, ikke prosess-ID: en prosess i tilstanden WANTED holder tilbake svaret sitt bare hvis dens egen forespørsel har strengt lavere tidsstempel enn den mottatte. P2 og P5 ber om adgang samtidig, og begge forespørslene får tidsstempel 8. Hva skjer, og hvordan rettes det?"}],
    "options": ["Begge sender ack til hverandre og går inn i den kritiske seksjonen samtidig; løsningen er å sammenligne paret (tidsstempel, prosess-ID), slik at alle forespørsler blir totalt ordnet",
                "Begge holder tilbake svaret, og det oppstår vranglås; løsningen er å bruke tidsavbrudd",
                "Ingenting går galt, fordi Lamport-klokker aldri gir to forespørsler samme tidsstempel",
                "Prosessen med høyest ID kommer alltid inn først, fordi den svarer sist"],
    "answer": 0,
    "why": "Med like tidsstempler er ingen av dem strengt lavere, så begge svarer den andre umiddelbart, begge får n − 1 ack og begge går inn: sikkerhetskravet (safety) brytes. Lamport-klokker kan gi samtidige hendelser på ulike prosesser samme verdi, så tidsstempelet alene gir ingen total orden. Forelesningen bruker derfor <T, p>, der prosess-ID bryter likhet. Vranglås ville bare oppstå hvis begge holdt tilbake svaret, og det gjør de ikke med regelen over.",
})

# ---- L06
Q.append({
    "points": 4, "topic": "replication", "calc": True,
    "blocks": [{"t": "b", "text": f"En tjeneste replikeres på n servere. Hver server er nede med sannsynlighet p = {_pct(AVAIL_P, 2)} (uavhengig av de andre), og tjenesten er tilgjengelig så lenge minst én server er oppe. Hva er det minste antallet servere n som gir tilgjengelighet på minst {_pct(AVAIL_TARGET * 100, 2)} %?"}],
    "options": ["n = 3", "n = 5", "n = 2", "n = 4"],
    "answer": 3,
    "why": "Tjenesten er nede bare hvis alle n er nede samtidig, så tilgjengeligheten er 1 − pⁿ. Med p = 0,08: n = 2 gir 1 − 0,0064 = 99,36 %, n = 3 gir 1 − 0,000512 = 99,9488 % (for lite), og n = 4 gir 1 − 0,00004096 ≈ 99,9959 %, som er over 99,99 %. n = 5 holder også, men er ikke det minste.",
})
Q.append({
    "points": 3, "topic": "replication", "calc": False,
    "blocks": [{"t": "b", "text": "I en gruppe multicaster P1 først a1 og deretter a2, mens P2 multicaster b uten å ha sett noen av P1 sine meldinger. Alle medlemmene i gruppen leverer meldingene i rekkefølgen a2, b, a1. Hvilke ordningsgarantier er oppfylt?"}],
    "options": ["FIFO og total orden, men ikke kausal orden",
                "Total orden, men verken FIFO eller kausal orden",
                "Kausal orden, fordi alle leverer i samme rekkefølge",
                "Ingen, fordi total orden alltid innebærer FIFO-orden"],
    "answer": 1,
    "why": "Total orden krever bare at alle leverer meldingene i samme rekkefølge, og det gjør de. FIFO krever at meldinger fra samme avsender leveres i sendingsrekkefølgen, men a2 leveres før a1. Kausal orden inneholder FIFO (a1 → a2 fordi de sendes av samme prosess), så den er også brutt. Total orden innebærer verken FIFO eller kausal orden; derfor kombinerer man ofte FIFO-total eller kausal-total.",
})
Q.append({
    "points": 3, "topic": "replication", "calc": False,
    "blocks": [{"t": "b", "text": "En prosess i en gruppe på fem sender en melding m med basic multicast, dvs. én pålitelig punkt-til-punkt-sending til hvert medlem etter tur. Den krasjer etter å ha sendt m til to av medlemmene. Hva er problemet, og hvordan løser reliable multicast (R-multicast) det?"}],
    "options": ["m kan bli levert to ganger hos de to som mottok den; R-multicast løser det med sekvensnumre",
                "Avsenderen rakk ikke å levere sin egen melding; R-multicast løser det ved at avsenderen alltid leverer lokalt først",
                "Noen korrekte medlemmer leverer m og andre aldri, så de er ikke enige om hva som er levert; i R-multicast videresender hver mottaker m til hele gruppen første gang den mottar den, før den leverer den",
                "Medlemmene leverer m i ulik rekkefølge i forhold til andre meldinger; R-multicast løser det med en sekvenser"],
    "answer": 2,
    "why": "Coulouris kaller kravet enighet (agreement): hvis én korrekt prosess leverer m, så leverer alle korrekte prosesser m. I forelesningens formulering av pålitelig kringkasting svarer det til terminering (alle feilfrie prosesser leverer en melding) sammen med enighet (ingen to feilfrie leverer ulike meldinger). Her leverer bare de to som mottok m, mens de andre aldri får den. I R-multicast sender hver prosess som mottar m for første gang, m videre til alle før den leverer m, så selv om avsenderen krasjer, får alle korrekte medlemmer meldingen. Duplikater og rekkefølge er andre egenskaper, og avsenderens egen levering er ikke problemet her.",
})
_fw, _fm = _fifo()
Q.append({
    "points": 4, "topic": "replication", "calc": True,
    "blocks": [{"t": "b", "text": f"En prosess bruker FIFO-ordnet multicast med sekvensnumre per avsender: en melding fra P leveres bare når den har sekvensnummeret rett etter den siste som er levert fra P; ellers legges den i hold-back-køen. Mottakeren har levert meldingene 1–{FIFO_DELIVERED} fra P. Deretter ankommer meldingene fra P i rekkefølgen {', '.join(map(str, FIFO_ARRIVALS))}. Når leveres melding {FIFO_ASK}, og hva er det største antallet meldinger i hold-back-køen rett etter at en ankomst er ferdig behandlet?"}],
    "options": [f"Melding {FIFO_ASK} leveres straks den ankommer, og hold-back-køen har høyst 1 melding",
                f"Melding {FIFO_ASK} leveres når melding 8 ankommer, og hold-back-køen har høyst 3 meldinger",
                f"Melding {FIFO_ASK} leveres når melding {_fw} ankommer, og hold-back-køen har høyst {_fm} meldinger",
                f"Melding {FIFO_ASK} leveres når melding 4 ankommer, og hold-back-køen har høyst {_fm} meldinger"],
    "answer": 2,
    "why": "Neste forventede er 4. 5 kommer og legges i køen {5}; 7 kommer, køen er {5, 7}; 4 kommer og leveres, og da kan også 5 leveres, køen er {7}; 8 kommer, køen er {7, 8}; 6 kommer og leveres, og deretter 7 og 8. Melding 7 leveres altså når 6 ankommer, og køen har aldri mer enn 2 meldinger etter en behandlet ankomst. Når 4 kommer, mangler fortsatt 6, så 7 kan ikke leveres da.",
})
_cd, _cl = _causal()
Q.append({
    "points": 4, "topic": "replication", "calc": True,
    "blocks": [
        {"t": "b", "text": f"Gruppen P1, P2, P3 bruker kausalt ordnet multicast med vektortidsstempler som i Coulouris: V[j] er antall meldinger fra P_j som er levert, og avsenderen øker sin egen komponent før den multicaster. P3 har nå V = {_vc_text(CO_V)}. P3 leverer en melding m fra P_j når V_m[j] = V[j] + 1 og V_m[k] ≤ V[k] for alle k ≠ j, og øker da V[j] med 1. Fire meldinger fra andre ankommer i rekkefølgen i tabellen. Hva skjer når alle fire har ankommet (og ingen andre meldinger kommer)?"},
        {"t": "table", "rows": _co_rows()},
    ],
    "options": ["m2, m1, m4 leveres i denne rekkefølgen; m3 blir liggende i hold-back-køen",
                "m2, m1 leveres i denne rekkefølgen; m3, m4 blir liggende i hold-back-køen",
                "m2, m4, m1 leveres i denne rekkefølgen; m3 blir liggende i hold-back-køen",
                "m1, m3, m4, m2 leveres i denne rekkefølgen; ingen blir liggende i hold-back-køen"],
    "answer": 0,
    "why": "m1 (2,3,3) venter, fordi P3 bare har levert 2 fra P2 og m1 forutsetter 3. m3 (4,3,3) venter fordi den er P1 sin fjerde, mens P3 bare har levert én fra P1. m4 (2,4,3) venter på både P2 sin tredje og P1 sin andre. m2 (1,3,2) er P2 sin tredje og kan leveres: V = (1,3,3). Da kan m1 leveres (V = (2,3,3)), og så m4 (V = (2,4,3)). m3 trenger P1 sin tredje melding, som ikke har kommet, så den blir liggende. m4 kan ikke leveres før m1, fordi den forutsetter P1 sin andre melding.",
})
Q.append({
    "points": 3, "topic": "replication", "calc": False,
    "blocks": [{"t": "b", "text": "En gruppe bruker synkron visningsbasert gruppekommunikasjon (view synchrony) og har visningen {A, B, C, D}. A multicaster m og krasjer rett etterpå. B leverer m og installerer deretter den nye visningen {B, C, D}. C overlever og installerer også {B, C, D}. Hva krever view synchrony av C?"}],
    "options": ["C kan levere m etter at den har installert {B, C, D}, så lenge den leverer m til slutt",
                "C må levere m før den installerer {B, C, D}, altså i den gamle visningen {A, B, C, D}",
                "C må forkaste m, fordi avsenderen A ikke er med i den nye visningen",
                "C må levere m bare hvis A kommer tilbake i en senere visning"],
    "answer": 1,
    "why": "View synchrony krever at to prosesser som leverer m, gjør det i samme visning, og at hvis p leverer m i v(g) og senere installerer v(g'), så leverer hver prosess q som installerer både v(g) og v(g') også m i v(g). Siden B leverte m i {A, B, C, D} og C installerer begge visningene, må C levere m før visningsskiftet (manglende meldinger sendes på nytt). Å levere m i den nye visningen eller å forkaste den bryter dette.",
})
Q.append({
    "points": 3, "topic": "replication", "calc": False,
    "blocks": [{"t": "b", "text": "En tjeneste bruker passiv replikering (primary-backup) med hot standby. En oppdateringsforespørsel får primæren til å trekke et tilfeldig tall og lagre det. Hva bør primæren sende til backupene for at de skal holde seg konsistente med primæren?"}],
    "options": ["Bare selve forespørselen, slik at hver backup utfører den i samme rekkefølge som primæren",
                "Bare svaret til klienten, slik at backupene kan sende det videre hvis primæren krasjer",
                "Ingenting under normal drift; den sender hele tilstanden først når den merker at den holder på å krasje",
                "Den oppdaterte tilstanden (eller endringen i den), svaret og forespørselens unike ID, slik at backupene ikke trenger å utføre operasjonen selv"],
    "answer": 3,
    "why": "I passiv replikering utfører bare primæren operasjonene og sender resultatet videre: den nye tilstanden, svaret og forespørsels-ID, slik at en backup som tar over, kan svare på en gjentatt forespørsel uten å utføre den på nytt. Derfor kan passiv replikering implementeres uten deterministiske operasjoner, slik forelesningen sier. Å sende bare forespørselen er aktiv replikering, der backupene ville trukket ulike tilfeldige tall. En krasjende prosess kan ikke regne med å rekke å sende noe.",
})

# ---- L08
Q.append({
    "points": 3, "topic": "comm-paradigms", "calc": False,
    "blocks": [{"t": "b", "text": "I versjon 1 av et meldingsbibliotek blokkerer send(m) til mottakeren har utført den tilsvarende receive. I versjon 2 returnerer send(m) så snart meldingen er kopiert til en lokal buffer, og avsenderen fortsetter mens meldingen overføres. Hvordan beskrives de to versjonene?"}],
    "options": ["Versjon 1 er synkron kommunikasjon, versjon 2 er asynkron kommunikasjon",
                "Versjon 1 er asynkron kommunikasjon, versjon 2 er synkron kommunikasjon",
                "Begge er synkrone, fordi meldingen til slutt kommer frem i begge versjonene",
                "Versjon 1 gir tidsfrakobling (time decoupling), versjon 2 gir romfrakobling (space decoupling)"],
    "answer": 0,
    "why": "Ved synkron kommunikasjon synkroniseres sender og mottaker: send blokkerer til den tilsvarende receive er utført. Ved asynkron kommunikasjon fortsetter avsenderen så snart meldingen er lagt i en lokal buffer, uten å vente på mottakeren. Synkron betyr ikke at meldingen garantert kommer frem, og tids- og romfrakobling handler om om partene må være aktive samtidig og om de må kjenne hverandre, ikke om blokkering i send.",
})
Q.append({
    "points": 3, "topic": "comm-paradigms", "calc": False,
    "blocks": [
        {"t": "b", "text": "En sensor legger målinger i en meldingskø (message-oriented middleware). Hvilken kommunikasjonsegenskap viser hver av de to observasjonene?"},
        {"t": "ol", "items": [["(i)", " Analysetjenesten er avslått om natten og henter nattens målinger fra køen neste morgen."],
                              ["(ii)", " Sensoren kjenner bare navnet på køen, ikke hvilken eller hvor mange tjenester som leser målingene."]]},
    ],
    "options": ["(i) romfrakobling (space decoupling), (ii) tidsfrakobling (time decoupling)",
                "(i) synkron kommunikasjon, (ii) tidsfrakobling (time decoupling)",
                "(i) asynkron kommunikasjon, (ii) tilgangstransparens (access transparency)",
                "(i) tidsfrakobling (time decoupling), (ii) romfrakobling (space decoupling)"],
    "answer": 3,
    "why": "Tidsfrakobling betyr at sender og mottaker ikke trenger å være aktive samtidig, noe en persistent meldingskø gir (i). Romfrakobling betyr at avsenderen ikke trenger å kjenne mottakerens identitet eller adresse; her adresserer sensoren bare køen (ii), som forelesningen kaller delvis frakobling for MOM, mens publish/subscribe gir full romfrakobling. Asynkron sending alene gjør ikke at mottakeren kan være avslått, og synkron kommunikasjon er det motsatte av (i).",
})

# ---- L10
Q.append({
    "points": 3, "topic": "paxos-transactions", "calc": False,
    "blocks": [{"t": "b", "text": "Transaksjon T endrer saldoen på konto K fra 500 til 700, men har ennå ikke committet. Transaksjon U leser saldoen 700, bruker den i en beregning og committer. Deretter avbrytes T, og saldoen settes tilbake til 500. Hvilket problem er dette?"}],
    "options": ["Tapt oppdatering (lost update)",
                "Skitten lesing (dirty read)",
                "Inkonsistent uthenting (inconsistent retrieval)",
                "Vranglås (deadlock)"],
    "answer": 1,
    "why": "Skitten lesing er når en transaksjon leser en verdi skrevet av en annen transaksjon som senere avbrytes; U har committet et resultat basert på en verdi som aldri fantes. Det bryter isolasjon (I i ACID), og strikt tofaselåsing hindrer det ved å holde skrivelåser til commit eller abort. Tapt oppdatering er når to transaksjoner skriver basert på samme gamle verdi, inkonsistent uthenting er når en lesetransaksjon ser en halvferdig oppdatering, og en vranglås er når transaksjoner venter på hverandres låser i en syklus.",
})
Q.append({
    "points": 3, "topic": "paxos-transactions", "calc": False,
    "blocks": [{"t": "b", "text": "En koordinator for en distribuert transaksjon bruker en enfaseprotokoll (one-phase commit): når klienten ber om commit, sender den «commit T» til alle serverne og gjentar meldingen til alle har kvittert. Server Y har like før oppdaget at T inngår i en lokal vranglås og må avbrytes. Hva er problemet med enfaseprotokollen her?"}],
    "options": ["Den blokkerer alltid når koordinatoren krasjer, mens 2PC aldri blokkerer",
                "Den krever at klienten kontakter hver server selv for å committe",
                "En server kan ikke avbryte ensidig (unilateral abort): den får aldri spørsmål om den kan committe, så Y har ingen måte å si nei på før beslutningen er tatt",
                "Den bruker flere meldingsrunder enn 2PC og er derfor tregere"],
    "answer": 2,
    "why": "Forelesningen sier at enfaseprotokollen ikke er nok fordi den ikke lar en server avbryte ensidig, for eksempel ved vranglås. I 2PC spør koordinatoren først CanCommit?, og en server som ikke kan committe, svarer Nei og avbryter; da blir beslutningen abort for alle. Også 2PC kan blokkere når koordinatoren svikter, klienten ser bare koordinatoren, og enfaseprotokollen bruker færre meldingsrunder, ikke flere.",
})
Q.append({
    "points": 4, "topic": "paxos-transactions", "calc": False,
    "blocks": [
        {"t": "b", "text": "To uavhengige 2PC-transaksjoner opplever hver sin krasj. Hva gjør den prosessen som kommer tilbake, ifølge gjenopprettingstabellen i forelesningen?"},
        {"t": "ol", "items": [["(i)", " I T1 kommer koordinatoren tilbake etter krasj. Loggen viser at den var i tilstanden Ready (hadde sendt CanCommit? og ventet på svar), og ingen beslutning var tatt."],
                              ["(ii)", " I T2 kommer en deltaker tilbake etter krasj. Loggen viser at den var i tilstanden Ready (hadde stemt Ja), men den vet ikke hva koordinatoren bestemte."]]},
    ],
    "options": ["(i) sender AbortTransaction(T1) til deltakerne, (ii) kaller GetDecision(T2) hos koordinatoren",
                "(i) sender CanCommit?(T1) på nytt og venter på svar, (ii) avbryter T2 ensidig",
                "(i) sender DoCommit(T1), (ii) committer T2 ensidig siden den stemte Ja",
                "(i) sender AbortTransaction(T1) til deltakerne, (ii) avbryter T2 ensidig uten å spørre"],
    "answer": 0,
    "why": "Tabellen i forelesningen sier at en koordinator som var i Ready, sender AbortTransaction, siden ingen commit-beslutning er tatt (og abort alltid er trygt da). En deltaker som var i Ready, har stemt Ja og har gitt fra seg retten til å avbryte ensidig; den kan heller ikke committe ensidig, så den må spørre koordinatoren med GetDecision(T). Derfor er alternativene der deltakeren avbryter eller committer på egen hånd, feil.",
})

EXAM = {
    "id": "ekstra-kth",
    "title": "Ekstra: KTH-temaer",
    "kind": "Ekstra øvingssett: nye oppgaver på temaene i KTH ID2201 sin spørsmålsbank (ikke en ekte eksamen)",
    "minutes": 240,
    "source": "KTH ID2201 Distributed Systems (Johan Montelius), eksempelspørsmål",
    "external": True,
    "questions": Q,
}
