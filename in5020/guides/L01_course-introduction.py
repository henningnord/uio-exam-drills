"""Study guide: L01 Introduction to distributed systems (definition, goals, implications, pitfalls, types)."""
from excal import Scene, GRAY, RED, GREEN

GUIDE = {
    "topic": "intro",
    "summary": "A distributed system is a set of components on networked computers that coordinate only by passing messages, yet should appear to its users as one coherent system. The lecture covers what such systems aim for (resource sharing, transparency, openness, scalability, fault tolerance, heterogeneity), the implications that make them hard (concurrency, no global clock, partial failure) and the false assumptions that trip up first-time developers.",
    "sections": [
        {
            "title": "What a distributed system is",
            "text": "Coulouris defines a distributed system as hardware or software components on networked computers that communicate and coordinate their actions only by passing messages. Tanenbaum takes the user's view: a collection of independent computers that appears to its users as a single coherent system. Such a system is usually organised as middleware, a software layer between the applications and the local operating systems that extends over all the machines.",
            "points": ["Middleware offers each application the same interface on every machine.",
                       "Type 1, distributed computing systems: cluster, grid and cloud computing (MapReduce, Hadoop).",
                       "Type 2, distributed information systems: transaction processing and enterprise application integration (RabbitMQ, Kafka).",
                       "Type 3, distributed pervasive systems: mobile and embedded devices, smart homes, sensor networks and IoT."],
            "scene": "L01-middleware",
            "steps": [],
        },
        {
            "title": "Goals and forms of transparency",
            "text": "The lecture lists six goals: resource sharing, distribution transparency, openness, scalability, fault tolerance and allowing heterogeneity. A system is transparent when it presents itself to users and applications as if it were a single computer. An open system offers services according to standard rules that describe their syntax and semantics, for example interfaces written in an IDL or WSDL, so components can be added or replaced.",
            "points": ["Access: hide differences in data representation and how a resource is accessed. Location: hide where it is.",
                       "Migration: hide that a resource may move. Relocation: hide that it may move while in use.",
                       "Replication: hide that it is replicated. Concurrency: hide that competing users share it. Failure: hide its failure and recovery.",
                       "Full transparency is not always wanted: there is a trade-off between transparency and performance."],
            "scene": None,
            "steps": [],
        },
        {
            "title": "Scalability and hiding latency",
            "text": "A scalable system stays effective when the number of users and resources grows a lot. Scalability has three dimensions: size (add users and resources easily), geography (users and resources far apart) and administration (the system spans many organisations). The scaling techniques are replication and caching, sharding (splitting data into parts spread over machines, as in DNS) and hiding communication latency, for example with asynchronous communication.",
            "points": ["Size problems are often caused by centralised solutions.",
                       "Geographical problems: synchronous communication that works in a LAN suffers over a slow, unreliable WAN.",
                       "Administrative problems: conflicting policies, complex management and security.",
                       "Caching is a special form of replication; consistent hashing spreads shards uniformly."],
            "scene": "L01-hide-latency",
            "steps": [
                "With a synchronous call the client sends a request to a remote server and then sits idle.",
                "Only when the reply has come back, a full network round trip later, can the client continue.",
                "With asynchronous communication the client sends the same request and keeps doing other useful work.",
                "The reply is handled when it arrives, so the latency is hidden instead of waited for.",
            ],
        },
        {
            "title": "Implications, pitfalls and partial failure",
            "text": "Because components run on separate machines and interact only through messages, a distributed system has concurrency, no global clock, independent failure of components, and communication that is unreliable, insecure and expensive. Independent failure means failures are partial: one component can fail while the others keep running, and the others often cannot tell what happened.",
            "points": ["Concurrency: processes read and update shared resources, so they need coordination (race conditions).",
                       "No global clock: ordering events across machines is hard.",
                       "Eight false assumptions: the network is reliable, secure and homogeneous; the topology does not change; latency is zero; bandwidth is infinite; transport cost is zero; there is one administrator.",
                       "Handling failures: detect (checksums), mask (retransmission), tolerate, recover (roll back) and use redundancy."],
            "scene": "L01-partial-failure",
            "steps": [
                "Case 1: the client's request is lost in the network, so the server never sees it.",
                "Case 2: the request arrives and the server does the work, but it crashes before it can reply.",
                "Case 3: the server replies, but the network is slow and the reply is still on its way.",
                "In all three cases the client only sees its timeout expire, so it cannot tell whether the operation happened.",
            ],
        },
    ],
    "remember": [
        "Key implications: concurrency and independent (partial) failure of components, plus no global clock; 'global clock available' and 'reliable communication' are wrong answers.",
        "All eight assumptions are false, e.g. 'the network is secure'; 'the network is unreliable' is simply true, not one of the false assumptions.",
        "Seven forms of transparency: access, location, migration, relocation, replication, concurrency, failure; relocation means moved while in use.",
        "Three dimensions of scalability: size, geographical and administrative.",
        "Coulouris: components communicate and coordinate only by passing messages; Tanenbaum: independent computers that appear as a single coherent system.",
    ],
}


def scenes():
    out = {}

    # Middleware layer spanning several machines (static)
    s = Scene()
    s.box(20, 20, 720, 56, "distributed applications", "blue", fs=18)
    s.box(20, 100, 720, 56, "middleware: same interface on every machine", "violet", fs=18)
    for i in range(3):
        x = 20 + i * 250
        s.box(x, 172, 220, 112, dashed=True, container=True)
        s.text(x + 110, 180, f"computer {i + 1}", 16, GRAY)
        s.box(x + 20, 214, 180, 52, "local OS", "gray", fs=18)
    s.box(20, 306, 720, 56, "network", "green", fs=18)
    out["L01-middleware"] = s

    # Hiding communication latency: synchronous vs asynchronous request
    s = Scene()
    s.box(10, 10, 740, 172, dashed=True, container=True)
    s.box(10, 198, 740, 172, dashed=True, container=True)
    s.text(640, 150, "synchronous", 16, GRAY); s.text(640, 340, "asynchronous", 16, GRAY)
    for y0 in (0, 190):
        s.text(50, 60 + y0, "client", 16); s.text(50, 130 + y0, "server", 16)
        s.line(90, 70 + y0, 740, 70 + y0, color=GRAY); s.line(90, 140 + y0, 740, 140 + y0, color=GRAY)
    s.arrow(120, 70, 300, 140, "1 request", lx=50, ly=-24, step=1)
    s.line(120, 70, 500, 70, color=RED, sw=6, step=1)
    s.text(310, 44, "client idle", 16, RED, step=1)
    s.arrow(320, 140, 500, 70, "2 reply", lx=50, ly=0, dashed=True, step=2)
    s.arrow(120, 260, 300, 330, "3 request", lx=50, ly=-24, step=3)
    s.line(120, 260, 740, 260, color=GREEN, sw=6, step=3)
    s.text(310, 234, "client keeps working", 16, GREEN, step=3)
    s.arrow(320, 330, 500, 260, "4 reply", lx=50, ly=0, dashed=True, step=4)
    out["L01-hide-latency"] = s

    # Partial failure: three different failures look the same to the client
    s = Scene()
    for y in (30, 150, 270):
        s.box(20, y, 120, 50, "client", "blue")
        s.box(620, y, 120, 50, "server", "green")
    s.arrow(142, 55, 380, 55, "1 request", step=1)
    s.text(420, 44, "lost", 18, RED, step=1)
    s.arrow(142, 175, 618, 175, "2 request", step=2)
    s.text(480, 185, "server did it, then crashed", 15, RED, step=2)
    s.arrow(142, 285, 618, 285, "3 request", step=3)
    s.arrow(618, 307, 420, 307, "reply still on its way", fs=15, lx=-20, ly=6, dashed=True, step=3)
    s.text(380, 348, "4 client: timeout, which case was it?", 16, RED, step=4)
    out["L01-partial-failure"] = s
    return out
