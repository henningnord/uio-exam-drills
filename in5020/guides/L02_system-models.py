"""Study guide: L02 System models (physical, architectural, fundamental: interaction and failure)."""
from excal import Scene, GRAY, RED, GREEN

GUIDE = {
    "topic": "system-models",
    "summary": "System models describe the common properties and design choices of distributed systems in one place. Physical models capture the hardware and network, architectural models capture the components, their roles and where they are placed, and fundamental models (interaction, failure and security) state the assumptions that decide what is possible at all.",
    "sections": [
        {
            "title": "Roles and placement: client-server, proxies, P2P",
            "text": "An architectural model describes the communicating entities (objects, components, web services), how they communicate (IPC, remote invocation, indirect communication), the role of each process and where things are placed. In client-server, servers manage resources and clients send them requests; in peer-to-peer all processes play similar roles. A proxy server is a cache shared by several clients that keeps recently used objects closer to them than the originals.",
            "points": ["Multiple servers: one service is realised by several server processes (for example LDAP or NIS).",
                       "Three kinds of cache: content distribution network (CDN), server cache and client (browser) cache.",
                       "Mobile code (applets, WebAssembly) is downloaded and run on the client; a mobile agent is code plus data that migrates between computers.",
                       "Buffering frees the data once it is consumed; a cache keeps its copy while memory allows, which cuts latency but risks stale data."],
            "scene": "L02-proxy-cache",
            "steps": [
                "Client 1 asks the proxy for a web page, but the proxy has no copy yet.",
                "On this cache miss the proxy fetches the page from the web server.",
                "The proxy keeps a copy of the page and passes it on to client 1.",
                "Client 2 later asks the proxy for the same page.",
                "The proxy answers from its cache without contacting the server, which cuts latency and server load.",
            ],
        },
        {
            "title": "Architectural patterns: layers, tiers, microservices",
            "text": "Architectural patterns are recurring structures that have been shown to work well. Layering stacks hardware and operating system (together the platform), middleware, and applications; tiering splits an application into user view and control, application logic and a database manager, often on different machines. Microservices decompose the tiers into smaller, independently deployable services, each with its own logic and data, that communicate over lightweight protocols.",
            "points": ["Thin clients move the complexity from the end-user device to the server (VNC, remote gaming).",
                       "Other patterns: proxy, brokerage and reflection.",
                       "Middleware types: distributed objects, distributed components, publish-subscribe, message queues, web services, peer-to-peer."],
            "scene": "L02-tiers-microservices",
            "steps": [],
        },
        {
            "title": "Interaction model: synchronous vs asynchronous",
            "text": "A synchronous distributed system has known bounds on the time of each process step, on message transmission delay and on clock drift. In an asynchronous system none of the three is bounded: steps, messages and clock drift can take arbitrarily long or be arbitrarily large. The Internet is essentially asynchronous, so the timeouts used there to detect failures rest on estimates and can be wrong.",
            "points": ["Many coordination problems can be solved in synchronous systems but not in asynchronous ones (the two army problem, agreement in Pepperland).",
                       "Communication performance: latency, bandwidth and jitter.",
                       "Physical clocks drift, so events are ordered with the happened-before relation and logical clocks."],
            "scene": "L02-sync-async-timeout",
            "steps": [
                "In a synchronous system p sends a ping to q and knows the latest time a reply can arrive.",
                "No reply comes before that bound, so p can correctly conclude that q has crashed.",
                "In an asynchronous system p sends the same ping, but can only guess a timeout.",
                "The timeout expires without a reply, and p cannot tell whether q has crashed or is just slow.",
                "The reply arrives later after all, so a crash verdict based on the timeout would have been wrong.",
            ],
        },
        {
            "title": "Failure model",
            "text": "The failure model classifies how processes and channels can fail, using a picture where p puts message m in its outgoing buffer, the channel carries it, and q takes it from its incoming buffer. Omission failures mean something is not done, arbitrary (Byzantine) failures mean any wrong behaviour, and timing failures mean a time bound is broken. A service can mask the failures of the service below it, as TCP gives a reliable byte stream on top of unreliable IP.",
            "points": ["Process omission: crash (other processes may not be able to detect the halt) vs fail-stop (others can detect it).",
                       "Timing failures (clock, process performance, channel performance) only apply in synchronous systems.",
                       "Reliable one-to-one communication = validity (every message is eventually delivered) + integrity (identical message, no duplicates)."],
            "scene": "L02-failure-types",
            "steps": [
                "Send omission: p completes the send, but m is never put into the outgoing message buffer.",
                "Channel omission: m is in the outgoing buffer but never arrives in q's incoming buffer.",
                "Receive omission: m is in q's incoming buffer, but q never receives it.",
                "Arbitrary (Byzantine) failure: a process or channel may do anything, such as deliver a corrupted or invented message.",
                "Timing failure: m does arrive, but later than the stated bound, which only counts in a synchronous system.",
                "Masking: a checksum turns a corrupted message (arbitrary failure) into a dropped one (omission), and retransmission then hides the omission.",
            ],
        },
    ],
    "remember": [
        "Physical model = hardware and network; architectural model = components, roles, placement; fundamental models = interaction, failure, security.",
        "Synchronous means known bounds on step time, message delay AND clock drift; only there can a timeout reliably detect a crash.",
        "Crash and fail-stop both halt for good; only a fail-stop halt can be detected by other processes.",
        "Three-tier to microservices: the tiers are decomposed into smaller, independently deployable services that communicate via lightweight protocols.",
        "A checksum converts an arbitrary failure into an omission failure; retransmission masks omission failures.",
    ],
}


def scenes():
    out = {}

    # Proxy server acting as a shared cache
    s = Scene()
    s.box(20, 50, 140, 56, "client 1", "blue")
    s.box(20, 270, 140, 56, "client 2", "blue")
    s.box(300, 40, 160, 300, col="yellow", container=True)
    s.text(380, 52, "proxy server", 18)
    s.box(600, 50, 140, 56, "web server", "green", fs=18)
    s.arrow(162, 68, 298, 68, "1 GET page", step=1)
    s.arrow(462, 68, 598, 68, "2 miss: GET", step=2)
    s.arrow(598, 92, 462, 92, "page", ly=6, dashed=True, step=2)
    s.box(315, 160, 130, 50, "cached page", "gray", fs=16, step=3)
    s.arrow(298, 92, 162, 92, "3 page", ly=6, dashed=True, step=3)
    s.arrow(162, 288, 298, 288, "4 GET page", step=4)
    s.arrow(298, 312, 162, 312, "5 cache hit", ly=6, dashed=True, step=5)
    out["L02-proxy-cache"] = s

    # Three-tier vs microservices (static)
    s = Scene()
    s.text(170, 10, "three-tier", 18)
    s.box(90, 50, 160, 50, "1 user view", "blue", fs=17)
    s.box(90, 150, 160, 50, "2 app logic", "yellow", fs=17)
    s.box(90, 250, 160, 50, "3 database", "gray", fs=17)
    s.arrow(170, 102, 170, 148); s.arrow(170, 202, 170, 248)
    s.text(575, 10, "microservices", 18)
    s.box(495, 50, 160, 50, "user view", "blue", fs=17)
    s.box(400, 140, 170, 200, dashed=True, container=True); s.text(485, 150, "service A", 16, GRAY)
    s.box(590, 140, 160, 200, dashed=True, container=True); s.text(670, 150, "service B", 16, GRAY)
    s.box(415, 190, 140, 50, "app logic", "yellow", fs=17); s.box(415, 270, 140, 50, "own data", "gray", fs=17)
    s.box(600, 190, 140, 50, "app logic", "yellow", fs=17); s.box(600, 270, 140, 50, "own data", "gray", fs=17)
    s.arrow(560, 102, 540, 188); s.arrow(600, 102, 620, 188)
    out["L02-tiers-microservices"] = s

    # Timeout-based crash detection: synchronous vs asynchronous
    s = Scene()
    s.box(10, 10, 740, 172, dashed=True, container=True)
    s.box(10, 198, 740, 172, dashed=True, container=True)
    s.text(600, 18, "synchronous", 16, GRAY); s.text(600, 206, "asynchronous", 16, GRAY)
    for y0 in (0, 190):
        s.text(45, 58 + y0, "p", 18); s.text(45, 128 + y0, "q", 18)
        s.line(80, 70 + y0, 740, 70 + y0, color=GRAY); s.line(80, 140 + y0, 740, 140 + y0, color=GRAY)
    s.arrow(120, 70, 220, 140, "1 ping", lx=48, ly=-22, step=1)
    s.line(420, 50, 420, 145, dashed=True, color=GREEN, step=1)
    s.text(420, 150, "known bound", 15, GREEN, step=1)
    s.text(590, 95, "no reply: q has crashed", 16, RED, step=2)
    s.arrow(120, 260, 220, 330, "3 ping", lx=48, ly=-22, step=3)
    s.line(420, 240, 420, 335, dashed=True, color=GRAY, step=3)
    s.text(420, 340, "guessed timeout", 15, GRAY, step=3)
    s.text(540, 285, "crashed or slow?", 16, RED, step=4)
    s.arrow(640, 330, 710, 260, "5 late reply", lx=-28, ly=-62, dashed=True, step=5)
    out["L02-sync-async-timeout"] = s

    # Where each failure type strikes on the way from p to q
    s = Scene()
    s.box(10, 40, 110, 60, "process p", fs=17)
    s.box(150, 40, 130, 60, "outgoing\nbuffer", "gray", fs=16)
    s.box(480, 40, 130, 60, "incoming\nbuffer", "gray", fs=16)
    s.box(640, 40, 110, 60, "process q", fs=17)
    s.arrow(122, 70, 148, 70); s.arrow(612, 70, 638, 70)
    s.arrow(282, 70, 478, 70, "channel", fs=16)
    for k, x in ((1, 135), (2, 380), (3, 625)): s.text(x, 76, "x", 20, RED, step=k)  # where m is lost
    s.text(135, 118, "1 send omission", 16, RED, step=1)
    s.text(380, 118, "2 channel omission", 16, RED, step=2)
    s.text(625, 118, "3 receive omission", 16, RED, step=3)
    s.text(380, 168, "4 arbitrary (Byzantine)", 16, RED, step=4)
    s.text(380, 218, "5 timing: too late", 16, RED, step=5)
    s.text(380, 280, "6 masking: checksum + retransmit", 16, GREEN, step=6)
    out["L02-failure-types"] = s
    return out
