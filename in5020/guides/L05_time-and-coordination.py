"""Study guide: L05 Time and coordination (logical clocks, vector clocks, snapshots, mutual exclusion, election)."""
from excal import Scene, GRAY, RED, BLUE, GREEN

GUIDE = {
    "topic": "time-coordination",
    "summary": "Processes in a distributed system have no shared clock, so the order of events has to be inferred from causality: the order on each process plus message exchange. The lecture builds logical time (Lamport clocks and vector clocks), uses it to define consistent global states and the Chandy–Lamport snapshot, and then turns to coordination: consensus, mutual exclusion and leader election.",
    "sections": [
        {
            "title": "Happened-before and Lamport clocks",
            "text": "Event x happened before y (x → y) if both are on the same process in that order, if x sends a message that y receives, or through a chain of such steps. Events with no such chain are concurrent (x || y). A Lamport (logical) clock is one counter per process that is consistent with this order.",
            "points": ["LC1: a process increments its counter by 1 before each event.",
                       "LC2: the counter is piggybacked on every message; the receiver sets C := max(C, t) and then applies LC1.",
                       "x → y implies C(x) < C(y), but C(x) < C(y) does not imply x → y."],
            "scene": "L05-lamport",
            "steps": [
                "Each process increments its own counter before each event: a = 1 and b = 2 on p1, e = 1 on p3.",
                "b sends m1 carrying 2; p2 takes max(0, 2) = 2 and adds 1, so c = 3.",
                "d is the next event on p2, so d = 4, and it sends m2 carrying 4.",
                "p3 receives m2: max(1, 4) = 4, plus 1, so f = 5.",
                "C(e) = 1 < C(b) = 2, yet no chain of events links them: e and b are concurrent.",
            ],
        },
        {
            "title": "Vector clocks",
            "text": "A vector clock keeps one counter per process, so with N processes a timestamp is a vector of N numbers. Entry j says how many events of process j the timestamped event depends on. Unlike Lamport clocks, vector clocks capture the happened-before relation exactly.",
            "points": ["VC2: before each event, process p increments its own entry V[p].",
                       "VC4 (receive): take the entry-wise max with the piggybacked vector, then increment your own entry.",
                       "V(x) < V(y) means every entry ≤ and the vectors differ; x → y ⟺ V(x) < V(y).",
                       "If neither V(x) ≤ V(y) nor V(y) ≤ V(x), then x || y."],
            "scene": "L05-vector-clocks",
            "steps": [
                "Each process increments its own entry: a = (1,0,0) and b = (2,0,0) on p1, e = (0,0,1) on p3.",
                "b sends m1 with (2,0,0); p2 takes the max with its (0,0,0) and increments its own entry, so c = (2,1,0).",
                "d = (2,2,0) is the next event on p2, and m2 carries this vector to p3.",
                "p3 takes max((0,0,1), (2,2,0)) = (2,2,1) and increments its own entry, so f = (2,2,2).",
                "Neither (2,0,0) ≤ (0,0,1) nor the reverse holds, so the vectors show that b and e are concurrent.",
                "A cut that contains f but not d is inconsistent: f's vector says 2 events of p2 came first, but the cut holds only 1.",
            ],
        },
        {
            "title": "Consistent cuts and the Chandy–Lamport snapshot",
            "text": "A cut takes a prefix of each process's history. It is consistent if, whenever it contains an event, it also contains every event that happened before it, so no message is received inside the cut without being sent inside it. The Chandy–Lamport protocol records such a consistent global state, including messages still in transit, while the system keeps running.",
            "points": ["Assumptions: no process or link fails, links are FIFO, and every pair of processes has a link in each direction.",
                       "First marker on channel c: record own state, set c to empty, send markers on all outgoing links, record the other incoming links.",
                       "Later marker on channel c: c's state = messages received on c since the process recorded its own state.",
                       "Vector-clock test: for the last events of the cut, V_i[j] ≤ V_j[j] for every pair of processes i, j."],
            "scene": "L05-snapshot",
            "steps": [
                "p (balance $100) starts the snapshot: it records its state, sends a marker to q and starts recording messages from q.",
                "Before the marker arrives, q sends $10 to p, so q's balance drops to $40.",
                "The marker reaches q: q records $40, sets channel p→q to empty, and sends a marker to p.",
                "The $10 reaches p after p recorded its state, so p logs it on channel q→p.",
                "q's marker reaches p, so channel q→p = {$10}: $100 + $40 + $10 = $150, a consistent state.",
            ],
        },
        {
            "title": "Mutual exclusion and leader election",
            "text": "Mutual exclusion lets one process at a time use a critical section (CS). It must be safe (at most one process in the CS), live (every request eventually succeeds) and ideally ordered (entry respects happened-before). Leader election picks a single coordinator, for example to replace a failed central server.",
            "points": ["Ricart–Agrawala: multicast a request stamped <T, p> and enter after n−1 acks; a process that is HELD, or WANTED with a smaller stamp, queues the request instead of acking.",
                       "Bully: election goes to higher ids, they send answer, and the winner sends coordinator to lower ids; the highest live id wins.",
                       "Bully costs n−2 messages in the best case and O(n²) in the worst; the ring-based election needs fewer messages.",
                       "Ring election: pass on the largest id seen; when an id comes back unchanged, its owner announces itself."],
            "scene": "L05-mutex",
            "steps": [],
        },
    ],
    "remember": [
        "Lamport: x → y ⇒ C(x) < C(y), not the converse. Vector clocks: x → y ⟺ V(x) < V(y), so only vector clocks detect concurrency.",
        "A cut that holds a receive but not its send is inconsistent. With vector clocks: V_i[j] ≤ V_j[j] for the last events in the cut, for all i, j.",
        "Chandy–Lamport needs FIFO links and no failures; a channel's state is what arrives after the receiver recorded itself and before the marker on that channel.",
        "Only Ricart–Agrawala satisfies ordering, at 2(n−1) messages per entry (n with multicast). The central server uses the fewest messages but is a bottleneck. The ring tolerates neither a lost message nor any single crash.",
        "Consensus is impossible in an asynchronous system where processes can fail, and impossible if at least a third of the processes are malicious (signatures help).",
    ],
}

YS = {"p1": 80, "p2": 190, "p3": 300}
EV = {"a": ("p1", 160), "b": ("p1", 280), "c": ("p2", 380), "d": ("p2", 600), "e": ("p3", 200), "f": ("p3", 690)}


def _timeline(s, names=("p1", "p2", "p3"), ys=None):
    ys = ys or YS
    for p in names:
        s.text(42, ys[p] - 12, p, 18)
        s.line(80, ys[p], 730, ys[p], color=GRAY)


def _event(s, name, label, step, fs=17):
    p, x = EV[name]
    y = YS[p]
    s.dot(x, y, step=step)
    if p == "p3": s.text(x, y + 14, label, fs, BLUE, step=step)      # bottom process: label below the line
    else: s.text(x + (45 if name == "c" else 0), y - 34, label, fs, BLUE, step=step)  # c: clear of the incoming m1


def scenes():
    out = {}

    # Lamport clocks on the lecture's example (a, b on p1; c, d on p2; e, f on p3)
    s = Scene()
    _timeline(s)
    _event(s, "a", "a: 1", 1); _event(s, "b", "b: 2", 1); _event(s, "e", "e: 1", 1)
    s.arrow(280, 80, 380, 190, "m1 carries 2", lx=-80, ly=4, fs=16, step=2)
    _event(s, "c", "c: 3", 2)
    _event(s, "d", "d: 4", 3)
    s.arrow(600, 190, 690, 300, "m2 carries 4", lx=-80, ly=4, fs=16, step=3)
    _event(s, "f", "f: 5", 4)
    s.text(380, 348, "C(e) = 1 < C(b) = 2, yet e || b", 18, RED, step=5)
    out["L05-lamport"] = s

    # Vector clocks on the same example
    s = Scene()
    _timeline(s)
    _event(s, "a", "a (1,0,0)", 1, 16); _event(s, "b", "b (2,0,0)", 1, 16); _event(s, "e", "e (0,0,1)", 1, 16)
    s.arrow(280, 80, 380, 190, "m1 (2,0,0)", lx=-78, ly=4, fs=16, step=2)
    _event(s, "c", "c (2,1,0)", 2, 16)
    _event(s, "d", "d (2,2,0)", 3, 16)
    s.arrow(600, 190, 690, 300, "m2 (2,2,0)", lx=55, ly=-30, fs=16, step=3)
    _event(s, "f", "f (2,2,2)", 4, 16)
    s.text(400, 6, "b (2,0,0) vs e (0,0,1): neither ≤ the other, so b || e", 16, RED, step=5)
    for (x1, y1, x2, y2) in [(490, 40, 490, 250), (490, 250, 746, 262), (746, 262, 746, 336)]:
        s.line(x1, y1, x2, y2, dashed=True, color=RED, step=6)
    s.text(330, 350, "cut has f but not d: inconsistent", 16, RED, step=6)
    out["L05-vector-clocks"] = s

    # Chandy–Lamport snapshot with two processes, two FIFO channels
    s = Scene()
    ys = {"p": 110, "q": 270}
    _timeline(s, ("p", "q"), ys)
    s.dot(150, 110, step=1); s.text(150, 76, "records $100", 16, GREEN, step=1)
    s.arrow(150, 110, 400, 270, "marker", lx=-62, ly=0, fs=16, color=RED, dashed=True, step=1)
    s.text(330, 120, "recording q→p", 16, GRAY, step=1)
    s.dot(250, 270, step=2); s.text(250, 284, "sends $10", 16, BLUE, step=2)
    s.arrow(250, 270, 500, 110, "$10", lx=58, ly=-4, fs=16, color=BLUE, step=2)
    s.dot(400, 270, step=3); s.text(400, 284, "records $40", 16, GREEN, step=3)
    s.text(400, 306, "channel p→q = { }", 15, GREEN, step=3)
    s.arrow(400, 270, 620, 110, "marker", lx=52, ly=-4, fs=16, color=RED, dashed=True, step=3)
    s.dot(500, 110, step=4); s.text(500, 76, "logs $10", 16, BLUE, step=4)
    s.dot(620, 110, step=5); s.text(640, 76, "q→p = {$10}", 16, GREEN, step=5)
    s.text(380, 344, "snapshot: $100 + $40 + $10 in transit = $150", 17, GREEN, step=5)
    out["L05-snapshot"] = s

    # Static comparison of the three mutual exclusion algorithms + bully election
    s = Scene()
    s.box(10, 20, 236, 140, "Central server\nrequest, grant, release\nfewest messages\nserver is a bottleneck\nordering: not ensured", "blue", fs=15)
    s.box(262, 20, 236, 140, "Ring\ntoken circulates\nmessages even when idle\nlong wait for the token\nordering: not ensured", "yellow", fs=15)
    s.box(514, 20, 236, 140, "Ricart–Agrawala\n2(n−1) messages per entry\n(n with multicast)\nany crash blocks it\nordering: yes", "green", fs=15)
    s.box(110, 200, 540, 130, "Leader election (bully)\nelection → processes with higher ids\nanswer ← back from any live higher id\nno answer: send coordinator → lower ids\nn−2 messages at best, O(n²) at worst", "violet", fs=16)
    out["L05-mutex"] = s
    return out
