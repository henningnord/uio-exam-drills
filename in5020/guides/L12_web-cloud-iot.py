"""Study guide: L12 Web-based systems, cloud and IoT (proxy caching, CDNs, cloud service models, IoT levels)."""
from excal import Scene, GRAY, RED, GREEN, BLUE, ORANGE, VIOLET

GUIDE = {
    "topic": "web-cloud-iot",
    "summary": "A tour of three kinds of large distributed systems. On the web, proxies cache documents near clients and content distribution networks (CDNs) redirect clients to nearby replica servers. Clouds sell compute, network and storage on demand in three service models (IaaS, PaaS, SaaS), and IoT systems connect uniquely identified things, with six reference designs that differ in where data is stored and analysed.",
    "sections": [
        {
            "title": "Web proxies and proxy caching",
            "text": "Besides browser-server applications for humans, the web also carries web services meant for automation. Between clients and web servers sit proxies, which can filter, log, compress and above all cache documents. In hierarchical caching a proxy that misses in its local cache asks the next-level proxy, and finally the request is forwarded to the web server; proxies keep a copy on the way back.",
            "points": ["Hierarchical caching reduces latency and traffic for popular documents, but increases latency for other documents; higher-level proxies need a lot of storage.",
                       "Cooperative caching (per organisation): on a miss, first ask neighbour proxies, then the web server; can be combined with hierarchical caching.",
                       "Cache update: pull with an If-Modified-Since GET, or lease-based propagation; less effective for dynamic content.",
                       "Replacement: LRU is common and performs well; specialised policies exist, e.g. Greedy-Dual."],
            "scene": "L12-proxy-caching",
            "steps": [
                "Client A sends its request to its proxy, which looks in its local cache and misses.",
                "The proxy asks the next-level proxy.",
                "The next-level proxy looks in its local cache and misses too.",
                "The request is forwarded to the web server.",
                "The page travels back and every proxy on the way stores a copy.",
                "Client B asks for the same page and gets it straight from the proxy cache, with no traffic further up.",
            ],
        },
        {
            "title": "Content distribution networks (CDN)",
            "text": "A CDN places replicas of content on servers spread over the Internet and sends each client to a good one. The design questions are where to place replicas, how to keep them consistent, and how to redirect client requests. In the Akamai design the redirection is done through DNS for the embedded documents of a page.",
            "points": ["Evaluation metrics: latency (time and number of hops), bandwidth, and financial cost.",
                       "Only embedded documents (images, video) come from the CDN; the base document comes from the origin web server.",
                       "Simple server-side backend: a request dispatcher spreads requests over several web servers, using round-robin DNS, a content-aware dispatcher that inspects HTTP requests, or a TCP-level switch."],
            "scene": "L12-cdn-redirect",
            "steps": [
                "The client gets the base document from the web server.",
                "The document comes back with references to embedded documents that point into the CDN.",
                "To fetch them, the client first looks up the CDN name in the regular DNS system.",
                "The client then asks the CDN DNS server, which returns the IP address of the client-best (nearby) CDN server.",
                "The client asks that CDN server for the embedded documents.",
                "The CDN server fetches them from the web server only if they are not already in its cache.",
                "The CDN server returns the embedded documents to the client.",
            ],
        },
        {
            "title": "Cloud computing: IaaS, PaaS and SaaS",
            "text": "Clouds are pay-per-use services offering on-demand compute, network and storage capacity. They are viewed as a layered architecture with three classes. The higher the class, the more the cloud provider manages and the less the customer has to configure.",
            "points": ["IaaS: virtualised computation, storage and communication on demand, with a choice of OS and software stack (Amazon EC2).",
                       "PaaS: an environment to create and deploy applications without knowing processors or memory (Google AppEngine).",
                       "SaaS: applications on top of the stack, used through web portals (Salesforce.com).",
                       "Five essential characteristics: on-demand self-service, elasticity, resource pooling, measured service, broad network access."],
            "scene": "L12-cloud-layers",
            "steps": [],
        },
        {
            "title": "IoT: physical design, logical design and levels",
            "text": "The Internet of Things is the worldwide network of interconnected objects that are uniquely addressable through standard protocols; RFID and wireless sensor networks are its enabling technologies. Physical design is about the things and their protocols; logical design is about functional blocks, communication models and APIs. Six reference designs (levels 1 to 6) differ in how many nodes there are and where data is stored and analysed.",
            "points": ["Characteristics: interoperable protocols, unique identity (IP address or URI), integrated into the information network, self-adapting.",
                       "Communication models: request-response, publish/subscribe, push-pull, exclusive pair; APIs are REST-based or WebSocket-based.",
                       "Main components: device, resource, controller service, database, web service, analysis component, application.",
                       "Protocols per layer, e.g. 802.15.4 LR-WPAN (link), 6LoWPAN and IPv6 (network), TCP/UDP, and HTTP, CoAP, MQTT, XMPP (application)."],
            "scene": "L12-iot-levels",
            "steps": [],
        },
    ],
    "remember": [
        "Hierarchical caching: on a miss the proxy asks the next-level proxy; cooperative caching: it asks neighbour proxies first.",
        "Akamai CDN: the base document comes from the origin; embedded documents are redirected via DNS to the client-best CDN server.",
        "IaaS = virtualised resources (EC2), PaaS = platform to build and deploy (AppEngine), SaaS = finished applications (Salesforce).",
        "IoT level 1 does everything locally; level 2 analyses locally but stores in the cloud; level 3 stores and analyses in the cloud.",
        "IoT level 5 adds a coordinator that collects data from the endpoints; level 6 has independent endpoints and a centralized controller.",
    ],
}


def scenes():
    out = {}

    # --- hierarchical proxy caching ---
    s = Scene()
    s.box(10, 120, 110, 56, "client A", "blue", fs=16)
    s.box(210, 120, 120, 56, "proxy", "yellow", fs=16)
    s.box(420, 120, 130, 56, "upper proxy", "yellow", fs=16)
    s.box(630, 120, 120, 56, "web server", "green", fs=16)
    s.arrow(122, 135, 208, 135, "1 get", step=1)
    s.text(270, 184, "1 miss", 16, RED, step=1)
    s.arrow(332, 135, 418, 135, "2 ask", step=2)
    s.text(485, 184, "3 miss", 16, RED, step=3)
    s.arrow(552, 135, 628, 135, "4 forward", ly=-40, step=4)
    s.arrow(628, 165, 552, 165, "5 page", ly=6, dashed=True, step=5)
    s.arrow(418, 165, 332, 165, dashed=True, step=5)
    s.arrow(208, 165, 122, 165, dashed=True, step=5)
    s.text(270, 208, "5 stored", 16, GREEN, step=5); s.text(485, 208, "5 stored", 16, GREEN, step=5)
    s.box(10, 280, 110, 56, "client B", "blue", fs=16, step=6)
    s.arrow(122, 295, 225, 180, step=6)
    s.text(420, 300, "6 hit at proxy: no server traffic", 16, GREEN, step=6)
    out["L12-proxy-caching"] = s

    # --- Akamai-style CDN redirection ---
    s = Scene()
    s.box(20, 40, 120, 56, "client", "blue", fs=18)
    s.box(610, 40, 140, 56, "web server", "green", fs=16)
    s.box(20, 300, 150, 56, "regular DNS", "gray", fs=16)
    s.box(290, 300, 150, 56, "CDN DNS", "yellow", fs=16)
    s.box(610, 190, 140, 56, "CDN server", "yellow", fs=16)
    s.arrow(142, 55, 608, 55, "1 get base document", step=1)
    s.arrow(608, 82, 142, 82, "2 document with CDN refs", ly=6, dashed=True, step=2)
    s.arrow(60, 98, 60, 298, "3 lookup", lx=50, ly=52, both=True, step=3)
    s.arrow(330, 298, 80, 98, "4 best server IP", lx=180, ly=57, fs=15, both=True, step=4)
    s.arrow(142, 92, 608, 200, "5 get embedded", lx=22, ly=-34, step=5)
    s.arrow(680, 188, 680, 98, "6 fetch if\nnot cached", lx=-60, ly=-23, fs=15, step=6)
    s.arrow(608, 235, 142, 104, "7 embedded docs", lx=45, ly=36, dashed=True, step=7)
    out["L12-cdn-redirect"] = s

    # --- cloud service models: who manages which layer ---
    s = Scene()
    layers = ["application", "OS + software stack", "virtual resources"]
    mine = {"IaaS": 2, "PaaS": 1, "SaaS": 0}  # how many top layers the customer manages
    for x0, (name, example) in zip((30, 280, 530), [("IaaS", "Amazon EC2"), ("PaaS", "Google AppEngine"), ("SaaS", "Salesforce.com")]):
        s.text(x0 + 100, 15, name, 20)
        for i, lab in enumerate(layers):
            s.box(x0, 55 + 60 * i, 200, 50, lab, "blue" if i < mine[name] else "gray", fs=16)
        s.text(x0 + 100, 240, example, 16, GRAY)
    s.box(30, 300, 24, 24, "", "blue"); s.text(64, 302, "you manage", 16, align="left")
    s.box(300, 300, 24, 24, "", "gray"); s.text(334, 302, "cloud provider manages", 16, align="left")
    out["L12-cloud-layers"] = s

    # --- IoT levels 1-6: where storage and analysis live ---
    s = Scene()
    s.text(35, 15, "level", 18); s.text(80, 15, "nodes", 18, align="left"); s.text(470, 15, "storage", 18); s.text(640, 15, "analysis", 18)
    s.line(10, 45, 750, 45, color=GRAY)
    col = {"local": ORANGE, "cloud": BLUE, "local + cloud": VIOLET}
    rows = [("1  single node", "local", "local"), ("2  single node", "cloud", "local"),
            ("3  single node", "cloud", "cloud"), ("4  monitoring nodes + observer nodes", "cloud", "local + cloud"),
            ("5  endpoints + coordinator", "cloud", "cloud"), ("6  endpoints + centralized controller", "cloud", "cloud")]
    for i, (nodes, store, ana) in enumerate(rows):
        y = 60 + 48 * i
        s.text(35, y, nodes[0], 16); s.text(80, y, nodes[3:], 16, align="left")
        s.text(470, y, store, 16, col[store]); s.text(640, y, ana, 16, col[ana])
    s.text(380, 350, "application: local in level 1, in the cloud in levels 2-6", 15, GRAY)
    out["L12-iot-levels"] = s
    return out
