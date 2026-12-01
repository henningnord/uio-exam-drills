"""Study guide: L03 Object-based distributed systems (RPC, marshalling, RMI)."""
from excal import Scene, GRAY, RED, BLUE

GUIDE = {
    "topic": "object-based",
    "summary": "Remote procedure call (RPC) and remote method invocation (RMI) let a program call code in another process as if it were a local call. Stubs hide the messaging, marshalling turns parameters into bytes both sides agree on, and remote object references let objects be called across machines.",
    "sections": [
        {
            "title": "An RPC, step by step",
            "text": "The client never talks to the network itself. It calls a local stub, which packs the call into a message. A stub on the server unpacks it and makes an ordinary local call.",
            "points": ["Stubs give access transparency: a remote call looks like a local one.",
                       "Both stubs are generated from the interface definition (IDL).",
                       "The client blocks until the reply arrives (synchronous RPC)."],
            "scene": "L03-rpc-steps",
            "steps": [
                "The client calls add(5, 7) on its local stub, exactly like a normal procedure call.",
                "The client stub marshals the procedure name and parameters into a request message and sends it.",
                "The server stub unmarshals the message and calls the real add(5, 7) on the server.",
                "The result 12 is marshalled by the server stub and sent back in a reply message.",
                "The client stub unmarshals the reply and returns 12 to the client, which carries on.",
            ],
        },
        {
            "title": "Marshalling and byte order",
            "text": "Machines store multi-byte numbers differently. Intel is little-endian (least significant byte first), SPARC is big-endian. Copying raw bytes between them changes the value.",
            "points": ["Marshalling = turning parameters into an agreed external data representation.",
                       "Examples: CORBA CDR, Sun XDR, Java serialization, XML or JSON.",
                       "The receiver converts from the external form to its own representation."],
            "scene": "L03-byte-order",
            "steps": [
                "An Intel (little-endian) client stores the integer 5 as the bytes 5, 0, 0, 0.",
                "A SPARC (big-endian) server reads the first byte as the most significant: 5 × 256³ = 83,886,080.",
                "The fix: both sides agree on one external data representation and convert to and from it.",
            ],
        },
        {
            "title": "The pieces of RMI",
            "text": "RMI extends RPC to objects. A remote object reference names an object anywhere in the system, and a few modules carry each invocation to it.",
            "points": ["Proxy: client-side stand-in for the remote object; marshals the invocation.",
                       "Remote reference module: translates between local and remote object references.",
                       "Dispatcher: picks the right skeleton method from the method id.",
                       "Skeleton: unmarshals arguments and calls the method on the servant."],
            "scene": "L03-rmi-parts",
            "steps": [],
        },
        {
            "title": "Passing parameters",
            "text": "Local calls can pass a pointer. Remote calls cannot, because the address means nothing on another machine.",
            "points": ["Ordinary (serializable) objects are copied: call-by-value.",
                       "Remote objects are passed as remote object references: effectively call-by-reference.",
                       "Call-by-copy/restore copies a value in and back out again, which is not the same as a true reference."],
            "scene": None,
            "steps": [],
        },
    ],
    "remember": [
        "A big-endian machine reading little-endian bytes [5, 0, 0, 0] sees 83,886,080, not 5.",
        "Stubs and skeletons are generated from the interface, not written by hand.",
        "RPC and RMI hide distribution, but not partial failure: a call can time out without telling you whether it ran.",
    ],
}


def scenes():
    out = {}

    s = Scene()
    s.box(10, 10, 300, 270, dashed=True, container=True); s.text(160, 20, "client machine", 16, GRAY)
    s.box(450, 10, 300, 270, dashed=True, container=True); s.text(600, 20, "server machine", 16, GRAY)
    s.box(40, 52, 220, 52, "client", "blue"); s.box(40, 192, 220, 52, "client stub", "yellow")
    s.box(490, 52, 220, 52, "add(a, b)", "green"); s.box(490, 192, 220, 52, "server stub", "yellow")
    s.arrow(80, 106, 80, 190, "1 add(5, 7)", lx=62, ly=-34, step=1)
    s.arrow(262, 206, 488, 206, "2 request", ly=-28, step=2)
    s.arrow(670, 190, 670, 106, "3 call", lx=-44, ly=-34, step=3)
    s.arrow(488, 232, 262, 232, "4 reply 12", ly=6, dashed=True, step=4)
    s.arrow(220, 190, 220, 106, "5 return 12", lx=-60, ly=4, step=5)
    out["L03-rpc-steps"] = s

    s = Scene()
    s.text(130, 10, "Intel (little-endian)", 18)
    for i, b in enumerate([5, 0, 0, 0]): s.box(20 + i * 56, 44, 50, 50, str(b), "blue", step=1)
    s.text(130, 104, "the integer 5", 16, GRAY, step=1)
    s.arrow(260, 69, 470, 69, "same bytes, no conversion", ly=-28, step=2)
    s.text(625, 10, "SPARC (big-endian)", 18)
    for i, b in enumerate([5, 0, 0, 0]): s.box(510 + i * 56, 44, 50, 50, str(b), "red", step=2)
    s.text(625, 104, "reads 83,886,080", 16, RED, step=2)
    s.box(200, 170, 360, 60, "external data representation", "green", fs=18, step=3)
    s.arrow(130, 132, 260, 168, step=3); s.arrow(500, 168, 625, 132, step=3)
    s.text(380, 244, "both sides convert to and from one agreed format", 16, GRAY, step=3)
    out["L03-byte-order"] = s

    s = Scene()
    s.box(10, 10, 320, 300, dashed=True, container=True); s.text(170, 20, "client", 16, GRAY)
    s.box(430, 10, 320, 300, dashed=True, container=True); s.text(590, 20, "server", 16, GRAY)
    s.box(30, 56, 130, 48, "object A", "blue", fs=18); s.box(180, 56, 130, 48, "proxy for B", "yellow", fs=17)
    s.box(30, 150, 280, 44, "remote reference module", fs=16)
    s.box(30, 236, 280, 44, "communication module", fs=16)
    s.box(450, 56, 130, 48, "skeleton", "yellow", fs=18); s.box(600, 56, 130, 48, "servant B", "green", fs=18)
    s.box(450, 150, 280, 44, "dispatcher for B's class", fs=16)
    s.box(450, 236, 280, 44, "communication module", fs=16)
    s.arrow(162, 80, 178, 80); s.arrow(312, 258, 448, 258, "request", ly=-26, fs=15)
    s.arrow(590, 234, 590, 196); s.arrow(590, 148, 515, 106); s.arrow(582, 80, 598, 80)
    out["L03-rmi-parts"] = s
    return out
