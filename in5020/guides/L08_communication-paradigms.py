"""Study guide: L08 Communication paradigms (MOM, publish-subscribe, epidemic dissemination)."""
import math
from excal import Scene, GRAY, RED, BLUE, GREEN, ORANGE

GUIDE = {
    "topic": "comm-paradigms",
    "summary": "A communication paradigm is a set of communication primitives that raises the abstraction above sockets. The lecture compares paradigms by addressing (space decoupling), persistence and time decoupling, and then looks at message-oriented middleware, publish-subscribe with content-based routing, and multicast by overlays or by gossip (epidemic dissemination).",
    "sections": [
        {
            "title": "Properties of a communication paradigm",
            "text": "Space decoupling is about addressing: raw IP addresses give none, logical names (DNS, queue names, aliases) give partial, and content-based addressing gives full decoupling. Persistence means messages are stored by the middleware, which gives time decoupling: sender and receiver need not be running at the same time. Transient communication only uses temporary buffers, so both sides must be active.",
            "points": ["Synchrony: fully synchronous, fully asynchronous, or intermediate (e.g. synchronised with the middleware only).",
                       "MPI: logical addresses for a group of nodes, transient, MPI_send/MPI_recv plus scatter/gather; for parallel computing, not designed to cope with failures.",
                       "MOM: persistent queues give full time decoupling.",
                       "Pub-sub interactions are declarative: subscribers declare interests and publishers publish without knowing who receives (content-based addressing)."],
            "scene": "L08-paradigm-table",
            "steps": [],
        },
        {
            "title": "Message-oriented middleware (MOM)",
            "text": "In MOM the sender puts a message into a queue named by a logical queue name, and the receiver later gets it from its local queue. The queuing layer translates queue names to addresses, and message brokers route between domains and convert message formats. Because queues are persistent, the receiver does not have to be running when the message is sent.",
            "points": ["API: put(msg, destination queue name) and get(local queue name).",
                       "Hierarchical queue names: {queue manager, internal id}.",
                       "Uses: e-mail, workflow, federated information systems (RabbitMQ, IBM MQ, Oracle AQ)."],
            "scene": "L08-mom",
            "steps": [
                "The sender calls put(msg, Q) while the receiver is not running; its queuing layer accepts the message.",
                "The queuing layer translates the queue name and forwards the message to a message broker.",
                "The broker converts the format for the destination and stores the message in the receiver's queue.",
                "Later the receiver starts and calls get(Q), and the stored message is delivered.",
            ],
        },
        {
            "title": "Publish-subscribe and content-based routing",
            "text": "Publishers publish events and subscribers register subscriptions; a set of brokers matches them. Subscriptions can be topic-based (possibly hierarchical, with wildcards), type-based, or content-based, where an event is a point in attribute space and a subscription is a range (a cuboid) in that space. Each broker keeps a routing table of filters per interface and forwards an event only where some filter matches.",
            "points": ["A subscriber connects to one broker, which matches and delivers its notifications.",
                       "A broker merges downstream filters into one summary for its neighbours (here a∈[0,3] and a∈[2,5] become a∈[0,5]).",
                       "Pub-sub gives full space decoupling; time decoupling and persistence are possible, not guaranteed."],
            "scene": "L08-pubsub-routing",
            "steps": [
                "R2 merges its subscribers' filters a∈[0,3] and a∈[2,5] into a∈[0,5] and sends that to R1, which records it in its routing table.",
                "A publisher hands the event a=4 to broker R1.",
                "R1 checks its table: 4 is outside [0,3], so S1 and S2 get nothing, but it matches a∈[0,5], so the event goes toward R2.",
                "R2 forwards the event only to S4 (a∈[2,5]); S3 (a∈[0,3]) does not receive it.",
            ],
        },
        {
            "title": "Epidemic (gossip) dissemination",
            "text": "Gossip spreads a message the way an epidemic spreads. Nodes are susceptible (have not seen it), infected (have it and spread it) or removed (have it but no longer spread it). In push gossip, an infected node runs t rounds (the infection period) and in each round sends the message to f random nodes (the fan-out) from its membership list, then becomes removed.",
            "points": ["Applications: failure detection, data aggregation, resource discovery, update propagation. Push is fast while few nodes are infected but slow to reach the last susceptible ones; pull is the opposite; push-pull combines them.",
                       "Bimodal delivery: depending on t and f, the message reaches almost all nodes or very few; when it spreads, it takes O(log N) rounds.",
                       "No loss detection or retransmission needed, but no hard guarantees; very resilient to churn.",
                       "Overlay multicast is more efficient and gives 100% delivery without churn, but repairing the overlay is costly; small-world: one random link per node gives short paths."],
            "scene": "L08-gossip",
            "steps": [
                "Round 1 (push, t = 2, f = 1): A sends the message to one random node, B.",
                "Round 2: A pushes to C and B pushes to D; A has now run t = 2 rounds and becomes removed.",
                "Round 3: B infects E, but C and D push to nodes that already have it; B becomes removed and F is still susceptible.",
                "With pull added (push-pull), susceptible F contacts a random node, E, finds it infected and pulls the message.",
            ],
        },
    ],
    "remember": [
        "Transient (sockets, MPI): no time decoupling. Persistent (MOM, persistent pub-sub): the middleware stores messages, so sender and receiver need not overlap in time.",
        "Space decoupling: raw sockets and RPC no/partial, MOM partial, pub-sub full.",
        "Pub-sub is declarative: subscribers declare interest and publishers publish without considering who receives the message.",
        "Epidemic node states: susceptible, infected, removed; parameters t (infection period) and f (fan-out).",
        "Gossip is probabilistic: it may not reach 100% of nodes even in a stable system, but it tolerates churn well.",
    ],
}


def _edge(a, b, r):
    """Arrow endpoints between two circle centres, shortened by r at both ends."""
    (x1, y1), (x2, y2) = a, b
    d = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    return x1 + ux * r, y1 + uy * r, x2 - ux * r, y2 - uy * r


def scenes():
    out = {}

    # --- Summary table (as on the slide) ---
    s = Scene()
    heads = [(280, "space decoupling"), (460, "time decoupling"), (640, "persistence")]
    for cx, h in heads: s.text(cx, 18, h, 17, GRAY)
    s.line(10, 52, 740, 52, color=GRAY)
    colour = {"no": RED, "no/partial": RED, "partial": ORANGE, "possible": ORANGE, "yes": GREEN, "full": GREEN}
    rows = [("Raw sockets", ["no/partial", "no", "no"]), ("RPC", ["no/partial", "no", "no"]),
            ("MOM", ["partial", "yes", "yes"]), ("Pub-sub", ["full", "possible", "possible"])]
    for i, (name, vals) in enumerate(rows):
        y = 68 + i * 76
        s.box(10, y, 160, 56, name, "blue", fs=18)
        for (cx, _), v in zip(heads, vals): s.text(cx, y + 16, v, 18, colour[v])
    out["L08-paradigm-table"] = s

    # --- MOM: put, broker, persistent queue, get later ---
    s = Scene()
    s.box(0, 10, 220, 300, dashed=True, container=True); s.text(110, 20, "sender machine", 16, GRAY)
    s.box(540, 10, 220, 300, dashed=True, container=True); s.text(650, 20, "receiver machine", 16, GRAY)
    s.box(20, 60, 180, 56, "sender", "blue", fs=18)
    s.box(20, 220, 180, 56, "queuing layer", "yellow", fs=17)
    s.box(290, 220, 180, 56, "message broker", "violet", fs=17)
    s.box(560, 220, 180, 56, "queuing layer", "yellow", fs=17)
    s.arrow(60, 118, 60, 218, "1 put(msg, Q)", fs=15, lx=80, ly=-10, step=1)
    s.arrow(202, 248, 288, 248, "2", fs=15, step=2)
    s.text(380, 290, "converts format", 15, GRAY, step=3)
    s.arrow(472, 248, 558, 248, "3", fs=15, step=3)
    s.text(650, 284, "msg stored in Q", 15, GREEN, step=3)
    s.box(560, 60, 180, 56, "receiver", "green", fs=18, step=4)
    s.arrow(600, 218, 600, 118, "4 get(Q)", fs=15, lx=60, ly=-10, step=4)
    s.text(380, 340, "receiver need not run at send time", 16, GRAY, step=4)
    out["L08-mom"] = s

    # --- Content-based routing (slide 17 example) ---
    s = Scene()
    s.box(10, 30, 140, 56, "S1: a in [0,3]", "green", fs=15)
    s.box(10, 280, 140, 56, "S2: a in [0,3]", "green", fs=15)
    s.box(610, 30, 140, 56, "S4: a in [2,5]", "green", fs=15)
    s.box(610, 280, 140, 56, "S3: a in [0,3]", "green", fs=15)
    s.box(220, 150, 100, 60, "R1", "yellow", fs=20)
    s.box(440, 150, 100, 60, "R2", "yellow", fs=20)
    s.line(152, 72, 218, 160, color=GRAY); s.line(80, 278, 218, 205, color=GRAY)
    s.line(608, 72, 542, 160, color=GRAY); s.line(608, 290, 542, 200, color=GRAY)
    s.arrow(438, 165, 322, 165, "a in [0,5]", fs=15, dashed=True, step=1)
    s.box(160, 240, 220, 110, "R1 routing table\nS1: a in [0,3]\nS2: a in [0,3]\ntoward R2: a in [0,5]", fs=15, step=1)
    s.box(210, 20, 120, 50, "publisher", "blue", fs=17, step=2)
    s.arrow(270, 72, 270, 148, "a=4", fs=15, lx=30, ly=-10, color=BLUE, step=2)
    s.arrow(322, 195, 438, 195, "a=4", fs=15, ly=4, color=BLUE, step=3)
    s.arrow(544, 185, 660, 88, "a=4", fs=15, lx=30, ly=0, color=BLUE, step=4)
    out["L08-pubsub-routing"] = s

    # --- Gossip: push rounds, then pull ---
    s = Scene()
    pos = {"A": (200, 55), "B": (370, 120), "C": (60, 150), "D": (230, 225), "E": (420, 300), "F": (80, 320)}
    for n, (x, y) in pos.items(): s.circle(x, y, 26, n, "gray", fs=18)
    infected_at = {"A": 0, "B": 1, "C": 2, "D": 2, "E": 3, "F": 4}
    for n, k in infected_at.items():
        x, y = pos[n]
        ring = s.ellipse(x - 33, y - 33, 66, 66, col="red", step=k, container=True)
        ring["backgroundColor"] = "transparent"
    def push(a, b, k, wasted=False):
        x1, y1, x2, y2 = _edge(pos[a], pos[b], 36)
        s.arrow(x1, y1, x2, y2, dashed=wasted, color=GRAY if wasted else RED, step=k)
    push("A", "B", 1)
    push("A", "C", 2); push("B", "D", 2)
    push("B", "E", 3); push("C", "D", 3, True); push("D", "A", 3, True)
    s.text(115, 45, "removed", 15, GRAY, step=2)
    s.text(450, 110, "removed", 15, GRAY, step=3)
    x1, y1, x2, y2 = _edge(pos["F"], pos["E"], 36)
    s.arrow(x1, y1 - 9, x2, y2 - 9, "pull?", fs=15, step=4)
    s.arrow(x2, y2 + 9, x1, y1 + 9, "message", fs=15, ly=6, color=RED, step=4)
    s.text(620, 20, "t = 2, f = 1", 16)
    s.text(620, 50, "red ring = infected", 16, RED)
    s.text(620, 80, "dashed = already had it", 16, GRAY)
    out["L08-gossip"] = s
    return out
