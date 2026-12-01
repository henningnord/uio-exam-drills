"""Study guide: L07 Mobile and ubiquitous computing (volatile systems, smart spaces, discovery, sensing)."""
from excal import Scene, GRAY, RED, GREEN

GUIDE = {
    "topic": "mobile-ubicomp",
    "summary": "Mobile and ubiquitous systems are volatile: devices move, fail and appear, and connectivity keeps changing. The lecture gives a common model for such systems (smart spaces, device model, volatile connectivity, spontaneous interoperation), shows how a device joins a smart space through a discovery service, and how systems are tied to the physical world through RFID and wireless sensor networks.",
    "sections": [
        {
            "title": "Volatile systems and smart spaces",
            "text": "In a volatile system, changes and failures are the normal case, not the exception. Devices and links fail, bandwidth changes, and components keep creating and breaking associations (logical communication relations) with each other. A smart space is a physical place, such as a room or a home, with embedded services that are offered only or mainly inside that space.",
            "points": ["Four model elements: smart spaces, device model, volatile connectivity, spontaneous interoperation.",
                       "Device model: limited energy (battery), few resources (CPU, memory), sensors and actuators for context awareness.",
                       "Volatile connectivity: disconnection, varying bandwidth and latency, packet loss; timeouts are hard to choose.",
                       "Spontaneous interoperation is not planned or designed in (physically driven), unlike a pre-configured email client and server."],
            "scene": None,
            "steps": [],
        },
        {
            "title": "Entering a smart space: discovery service",
            "text": "A device that appears in a smart space must bootstrap itself: find the services it should associate with, and only those inside the space. A discovery service is a directory where services register and clients look them up. Registrations are leases, so a service that disappears without saying goodbye is removed automatically.",
            "points": ["Interface: lease := register(address, attributes), refresh(lease), deregister(lease), serviceSet := query(attributeSpecification).",
                       "Boundary principle: smart spaces need system boundaries that match meaningful spaces (territorial or administrative), not radio range.",
                       "In Jini (Apache River) a client finds the lookup service by multicast; the lookup service answers 'here I am'.",
                       "Discovery protocols must be cheap in energy and bandwidth, and work without pre-existing infrastructure."],
            "scene": "L07-smart-space-discovery",
            "steps": [
                "The printer in the hotel room calls register(address, attributes) at the lookup service and gets a lease back.",
                "The printer keeps its record alive by calling refresh(lease) before the lease runs out.",
                "A laptop enters the room, finds the lookup service by multicast and calls query(printing).",
                "The lookup service returns the printer in this room only; printer 2 next door is outside the boundary.",
                "The laptop now uses the printing service directly: a spontaneous association.",
                "The printer leaves and stops refreshing, so its lease expires and the lookup service removes the record.",
            ],
        },
        {
            "title": "Serverless discovery: push and pull",
            "text": "Not every smart space has a machine that can host a directory server. In serverless discovery the devices themselves together implement a distributed discovery service, using multicast.",
            "points": ["Push model: services multicast (advertise) their descriptions regularly; clients run their queries against these.",
                       "Pull model: clients multicast their query; devices with matching services respond.",
                       "Both are relatively resource demanding (battery, bandwidth) in their pure form.",
                       "Interoperation: keep interfaces identical across many components (Unix pipes, HTTP GET/POST), i.e. data-oriented; models are event systems (asynchronous), tuple spaces (synchronous) and direct device interoperation."],
            "scene": "L07-discovery-push-pull",
            "steps": [],
        },
        {
            "title": "Sensing: RFID and wireless sensor networks",
            "text": "Context is an aspect of an entity's physical circumstances (location, temperature, presence) that matters to the system; a context-aware system senses it and adapts its behaviour. RFID readers trigger tags to send their unique ID, like an electronic barcode. A wireless sensor network (WSN) is many small, cheap nodes that sense, process, route for each other and organise themselves without infrastructure.",
            "points": ["In-network processing: computing costs far less energy than radio communication, so nodes combine data before sending.",
                       "Disruption-tolerant networking: store-and-forward rather than end-to-end transfer.",
                       "Data-oriented programming: nodes may fail, so programs should not refer to single nodes.",
                       "Sensor data is organised in hierarchies: higher nodes give more abstract values (\"device is in Frank's Cafe\")."],
            "scene": "L07-wsn-aggregation",
            "steps": [
                "Each of the four sensor nodes sends its temperature reading one hop to its parent node.",
                "The parent nodes process the data in the network: each keeps only the highest value (23 and 25).",
                "Each parent forwards one aggregated value towards the base station.",
                "The base station gets the overall maximum, 25, with 6 radio transmissions instead of 8 for relaying every raw reading.",
            ],
        },
    ],
    "remember": [
        "Volatile system: changes and failures are common, not exceptional.",
        "Boundary principle: smart-space boundaries should correspond to meaningful physical or administrative spaces (not GPS or signal range).",
        "Discovery: register() returns a lease; a service that vanishes stops refreshing and is dropped when the lease expires.",
        "Directory server vs serverless discovery; serverless push = services advertise, pull = clients multicast queries.",
        "5G is an enabler: up to 10 Gbit/s theoretical, about 1 Gbit/s user rate, 1 ms latency in the radio network, mobility up to 500 km/h.",
    ],
}


def scenes():
    out = {}

    # --- entering a smart space: lookup service with leases ---
    s = Scene()
    s.box(10, 10, 560, 360, dashed=True, container=True); s.text(290, 16, "smart space: hotel room", 16, GRAY)
    s.box(590, 40, 160, 170, dashed=True, container=True); s.text(670, 48, "next room", 16, GRAY)
    s.box(605, 90, 130, 50, "printer 2", "gray", fs=18)
    s.text(670, 160, "outside boundary", 15, GRAY)
    s.box(180, 40, 220, 56, "lookup service", "yellow", fs=18)
    s.box(20, 280, 140, 50, "printer", "green", fs=18)
    s.arrow(60, 278, 190, 98, "1 register", lx=-52, ly=-38, step=1)
    s.arrow(110, 278, 240, 98, "2 refresh(lease)", lx=102, ly=2, dashed=True, step=2)
    s.box(420, 280, 140, 50, "laptop", "blue", fs=18, step=3)
    s.arrow(440, 278, 340, 98, "3 query", lx=-26, ly=32, step=3)
    s.arrow(380, 98, 500, 278, "4 printer", lx=34, ly=-48, dashed=True, step=4)
    s.arrow(418, 305, 162, 305, "5 print", step=5)
    s.text(485, 44, "6 lease expired", 16, RED, step=6)
    s.text(485, 64, "record removed", 16, RED, step=6)
    s.text(90, 340, "printer has left", 16, RED, step=6)
    out["L07-smart-space-discovery"] = s

    # --- serverless discovery: push vs pull ---
    s = Scene()
    s.box(10, 10, 360, 330, dashed=True, container=True); s.text(190, 20, "push: services advertise", 16, GRAY)
    s.box(120, 70, 140, 50, "service", "green", fs=18)
    s.box(30, 240, 130, 50, "client", "blue", fs=18); s.box(220, 240, 130, 50, "client", "blue", fs=18)
    s.arrow(160, 122, 95, 238); s.arrow(220, 122, 285, 238)
    s.text(190, 170, "advertise", 16)
    s.text(190, 304, "clients match locally", 15, GRAY)
    s.box(390, 10, 360, 330, dashed=True, container=True); s.text(570, 20, "pull: clients multicast queries", 16, GRAY)
    s.box(500, 70, 140, 50, "client", "blue", fs=18)
    s.box(410, 240, 130, 50, "service", "gray", fs=18); s.box(600, 240, 130, 50, "service", "green", fs=18)
    s.arrow(540, 122, 475, 238); s.arrow(600, 122, 665, 238)
    s.text(570, 170, "query", 16)
    s.arrow(705, 238, 645, 108, dashed=True)
    s.text(712, 152, "reply", 16, GREEN)
    s.text(570, 304, "only a match replies", 15, GRAY)
    out["L07-discovery-push-pull"] = s

    # --- WSN in-network aggregation (max temperature) ---
    s = Scene()
    s.box(300, 20, 160, 50, "base station", "yellow", fs=16)
    s.circle(220, 170, 30, "P", "violet"); s.circle(540, 170, 30, "Q", "violet")
    for x, name in [(130, "s1"), (300, "s2"), (460, "s3"), (630, "s4")]:
        s.circle(x, 310, 26, name, "green", fs=15)
    s.arrow(144, 288, 204, 195, "21", lx=-24, ly=-10, step=1)
    s.arrow(287, 287, 235, 196, "23", lx=24, ly=-10, step=1)
    s.arrow(473, 287, 525, 196, "19", lx=-24, ly=-10, step=1)
    s.arrow(616, 288, 556, 195, "25", lx=24, ly=-10, step=1)
    s.text(130, 160, "max 23", 16, GREEN, step=2); s.text(630, 160, "max 25", 16, GREEN, step=2)
    s.arrow(245, 154, 330, 72, "23", lx=-24, ly=-10, step=3)
    s.arrow(518, 150, 430, 72, "25", lx=34, ly=-10, step=3)
    s.text(530, 35, "max 25", 16, GREEN, step=4)
    s.text(380, 352, "6 transmissions instead of 8", 15, GRAY, step=4)
    out["L07-wsn-aggregation"] = s
    return out
