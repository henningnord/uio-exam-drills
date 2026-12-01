"""Study guide: L09 Peer-to-peer systems (Napster, routing overlays, Pastry)."""
from excal import Scene, GRAY, RED, BLUE, GREEN

GUIDE = {
    "topic": "p2p",
    "summary": "In a peer-to-peer system every node is both client and server and contributes its own resources, so processing and network load are spread over all participants instead of a central server. The hard part is placing data on many unreliable nodes and finding it again, which P2P middleware solves with a routing overlay such as Pastry, a distributed hash table.",
    "sections": [
        {
            "title": "What peer-to-peer means",
            "text": "Client-server designs concentrate processing and traffic on the server, which limits scalability and fault tolerance. In P2P all nodes have the same capabilities and responsibilities, the system organises itself without a central administrator, and nodes may come and go at any time (churn). Its effectiveness depends on the algorithms for placing data and finding it again.",
            "points": ["The P2P network is an overlay: an application-level network on top of the Internet.",
                       "Resources are named by GUIDs from a secure hash (e.g. SHA-1), spread randomly over nodes.",
                       "Functional needs: locate resources, add/remove resources and nodes, simple API. Non-functional: global scalability, load balancing, local interaction, churn, security, anonymity.",
                       "Overlay routing vs IP: a huge flat GUID space, randomised placement, fast table updates, and routing to the nearest replica."],
            "scene": None,
            "steps": [],
        },
        {
            "title": "Napster: a central index",
            "text": "Napster kept the files on the peers but the index of who holds what on central servers. A peer asks the index where a file is, then fetches the file directly from another peer. The central index made Napster simple, but the need to maintain a central index limited its scalability.",
            "points": ["Only the index is centralised; file transfer is peer-to-peer.",
                       "Alternatives to a central index (G09): distributed hash tables such as Pastry (prefix routing over a GUID ring) and Chord (finger tables)."],
            "scene": "L09-napster",
            "steps": [
                "A peer sends a file location request to the Napster server.",
                "The server looks up its index and returns a list of peers offering the file.",
                "The peer sends a file request directly to one of those peers.",
                "That peer delivers the file directly, without passing through the server.",
                "The requesting peer sends an index update, since it now holds the file too.",
            ],
        },
        {
            "title": "Pastry: routing by GUID prefix",
            "text": "Pastry is a distributed hash table: put(GUID, data), get(GUID) and remove(GUID), where a message for a GUID is delivered to the live node with the numerically closest GUID. Each node has a leaf set (the l nodes just below and l just above it in the circular GUID space) and a routing table whose row p holds nodes that share the first p hex digits with it. Each hop forwards to a node sharing at least one more digit with the destination, so delivery takes about log16 N hops.",
            "points": ["If the destination is within the leaf set, forward to the leaf-set node closest to it.",
                       "Otherwise use R[p,i]: p = length of the common prefix, i = the next digit of the destination.",
                       "If R[p,i] is empty, forward to any known node numerically closer to the destination.",
                       "Leaf sets alone give correct but slow routing around the circle."],
            "scene": "L09-pastry-route",
            "steps": [
                "65A1FC shares no prefix with D46A1C, so it forwards to R[0,D], here D13DA3.",
                "D13DA3 shares 'D', so it forwards to R[1,4], here D4213F.",
                "D4213F shares 'D4', so it forwards to R[2,6], here D462BA.",
                "D462BA shares 'D46' and, on this last hop, forwards straight to D46A1C (the leaf set or R[3,A] gives the same node), which receives the message.",
            ],
        },
        {
            "title": "Joining and failures in Pastry",
            "text": "A new node X computes its GUID and sends a join message to a node A it already knows; the message is routed like any other toward the node Z whose GUID is numerically closest to X. The nodes along the path give X the information it needs to build its own tables. Leaving or failing nodes are noticed through heartbeats and repaired.",
            "points": ["Join, leave and failure each cost O(log N) messages.",
                       "Nodes send heartbeats to their leaf set; a failed node's neighbours repair their leaf sets by asking a node close to it for its leaf set.",
                       "Routing tables are repaired on discovery, when a routing request fails; clients retransmit, and MSPastry adds per-hop acks."],
            "scene": "L09-pastry-join",
            "steps": [
                "The new node X sends Join(X) to A, a node it already knows.",
                "The join message is routed in the usual way via B and C to Z, the node with the GUID numerically closest to X.",
                "A, B, C and Z send relevant parts of their routing tables and leaf sets to X.",
                "X builds its own routing table and leaf set and sends them back to A, B, C and Z.",
            ],
        },
    ],
    "remember": [
        "Pastry delivers a message to any GUID in O(log N) hops (about log16 N); if no node has that GUID, the numerically closest live node gets it.",
        "The leaf set holds 2l entries: the l numerically closest smaller and l closest larger GUIDs.",
        "Squirrel (G09): 1.8 hops with 105 nodes and 4.11 with 36,000 nodes fit log16 105 = 1.7 and log16 36000 = 3.8.",
        "Napster's central index limits scalability; DHTs such as Pastry and Chord distribute the index.",
        "Pastry repairs leaf sets right away (heartbeats) but routing tables only when a failure is discovered.",
    ],
}


def scenes():
    out = {}

    # --- Napster ---
    s = Scene()
    s.box(250, 10, 200, 70, "Napster server\n(index)", "yellow", fs=17)
    s.box(20, 290, 190, 60, "requesting peer", "blue", fs=17)
    s.box(550, 290, 190, 60, "peer with file", "green", fs=17)
    s.arrow(50, 288, 270, 82, "1", fs=16, lx=-14, ly=-14, step=1)
    s.arrow(340, 82, 120, 288, "2", fs=16, lx=14, ly=-6, step=2)
    s.arrow(212, 305, 548, 305, "3 file request", fs=15, step=3)
    s.arrow(548, 335, 212, 335, "4 file delivered", fs=15, ly=4, step=4)
    s.arrow(190, 288, 410, 82, "5", fs=16, lx=14, ly=-6, step=5)
    s.text(475, 110, "1 file location request", 15, align="left", step=1)
    s.text(475, 135, "2 list of peers with file", 15, align="left", step=2)
    s.text(475, 160, "5 index update", 15, align="left", step=5)
    out["L09-napster"] = s

    # --- Pastry prefix routing, 65A1FC -> D46A1C ---
    s = Scene()
    nodes = ["65A1FC", "D13DA3", "D4213F", "D462BA", "D46A1C"]
    notes = ["shares nothing → R[0,D]", "shares D → R[1,4]", "shares D4 → R[2,6]", "shares D46 → last hop"]
    for i, n in enumerate(nodes):
        y = 20 + i * 72
        s.box(20, y, 150, 46, n, "green" if i == 4 else "blue", fs=18, step=i)
        if i < 4:
            s.text(200, y + 12, notes[i], 16, align="left", step=i + 1)
            s.arrow(95, y + 48, 95, y + 70, step=i + 1)
    s.text(610, 20, "key D46A1C", 18, RED)
    s.text(610, 60, "one more shared", 15, GRAY)
    s.text(610, 80, "digit per hop", 15, GRAY)
    s.text(610, 320, "about log16(N) hops", 16, GREEN, step=4)
    out["L09-pastry-route"] = s

    # --- Pastry join ---
    s = Scene()
    for x, n in [(20, "A"), (220, "B"), (420, "C"), (620, "Z")]:
        s.box(x, 30, 120, 50, n, "yellow", fs=20)
    s.box(310, 290, 140, 56, "X (new)", "blue", fs=18)
    s.arrow(308, 310, 60, 82, "1 Join(X)", fs=15, lx=-70, ly=-10, step=1)
    s.arrow(142, 55, 218, 55, "Join(X)", fs=15, step=2)
    s.arrow(342, 55, 418, 55, "Join(X)", fs=15, step=2)
    s.arrow(542, 55, 618, 55, "Join(X)", fs=15, step=2)
    s.text(680, 90, "closest to X", 15, GRAY, step=2)
    for x1, x2 in [(110, 335), (280, 365), (480, 395), (680, 430)]:
        s.arrow(x1, 82, x2, 288, dashed=True, color=GREEN, step=3)
    s.text(640, 185, "3 routing info", 15, GREEN, step=3)
    s.text(380, 355, "4 X builds its tables, sends them to A, B, C, Z", 15, step=4)
    out["L09-pastry-join"] = s
    return out
