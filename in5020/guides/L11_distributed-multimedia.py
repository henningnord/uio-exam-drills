"""Study guide: L11 Distributed multimedia systems (QoS, admission control, jitter, traffic shaping, adaptation)."""
from excal import Scene, GRAY, RED, GREEN

GUIDE = {
    "topic": "multimedia",
    "summary": "Continuous media such as audio and video have an implicit time dimension, so data must arrive and be played out on time, not just correctly. The key mechanism is QoS management: map QoS requirements to resources, admit a stream only if the resources exist, and schedule them. When resources cannot be reserved, as on the best-effort Internet, the system compensates with playout buffers, traffic shaping and media scaling.",
    "sections": [
        {
            "title": "QoS negotiation and admission control",
            "text": "Quality of Service (QoS) is a non-functional specification: it says how well a function must perform, not what it does. For a stream the main parameters are bandwidth (rate of data flow), latency (time for one data element from source to destination) and loss rate. A resource manager admits a new stream only if the resources it needs are still free; otherwise it negotiates a lower quality or refuses.",
            "points": ["QoS categories: timeliness (end-to-end delay, jitter), volume (frames per second), reliability (frame loss, bit error rate).",
                       "Admission test covers CPU schedulability, buffer space, bandwidth and devices.",
                       "Pessimistic allocation reserves for the worst case (deterministic guarantee, under-utilisation); optimistic uses the average case (statistical guarantee); no reservation is best effort.",
                       "CPU scheduling: EDF (earliest deadline first, optimal, dynamic) and RM (rate monotonic: shortest period first)."],
            "scene": "L11-admission-control",
            "steps": [
                "Stream A asks the QoS manager for 4 Mbit/s; 10 are free, so it is admitted and the bandwidth is reserved.",
                "Stream B asks for 3 Mbit/s; 6 are free, so it is admitted too and 3 remain.",
                "Stream C asks for 5 Mbit/s, but only 3 are left, so the admission test fails.",
                "The QoS manager negotiates a reduced provision: C accepts 3 Mbit/s (lower quality) and is admitted.",
                "Stream D asks for 2 Mbit/s, but nothing is left and no reduction can help, so D may not proceed.",
            ],
        },
        {
            "title": "Jitter compensation with a playout buffer",
            "text": "IP gives best effort only: packets can be lost and their delay varies. This variation in delay is called jitter. A playout buffer at the receiver turns the variable network delay into one fixed delay, so the media can be played at a steady rate.",
            "points": ["TCP retransmits lost packets but gives no timing guarantees; UDP does not retransmit and suits live streaming.",
                       "RTP is an application-level protocol that carries timing information in each packet; RTSP and SIP control sessions (SETUP, PLAY, PAUSE).",
                       "A longer playout delay hides more jitter but adds latency; a packet that arrives after its slot leaves a gap."],
            "scene": "L11-playout-buffer",
            "steps": [
                "The source sends packets 1 to 5 at a steady rate, one every 20 ms.",
                "Each packet is delayed differently in the network (30 to 55 ms), so they arrive unevenly: this is jitter.",
                "Arriving packets are not played at once but wait in the playout buffer.",
                "Playback starts 70 ms after packet 1 was sent and then takes one packet every 20 ms, so the output is smooth.",
                "With a playout delay of only 50 ms, packet 4 would arrive at 115 ms and miss its 110 ms slot, leaving a gap.",
            ],
        },
        {
            "title": "Traffic shaping: leaky bucket and token bucket",
            "text": "Compression makes the bandwidth a stream needs vary over time, so it arrives in bursts. Traffic shaping uses a smoothing buffer at the sender to regulate this. The two classic shapers differ in how much burst they let through.",
            "points": ["Leaky bucket: data leaves at a fixed rate whatever comes in, so bursts are eliminated.",
                       "Token bucket: tokens are generated at a fixed rate and stored up to the bucket size; sending a packet uses a token.",
                       "Token bucket gives a maximum burst size equal to the bucket size, while the long-term rate stays at the token rate."],
            "scene": "L11-traffic-shaping",
            "steps": [
                "A burst of 6 packets arrives at the sender at once.",
                "The leaky bucket lets them out at a fixed 2 packets per tick, so the output is 2, 2, 2 and the burst is gone.",
                "The token bucket has been idle and has saved tokens, but never more than its size: 4 tokens.",
                "Each packet uses one token, so 4 packets leave at once in tick 1: the burst is limited by the bucket size.",
                "The last 2 packets wait for the 2 new tokens and leave in tick 2.",
            ],
        },
        {
            "title": "Stream adaptation: scaling and filtering",
            "text": "Without QoS guarantees and without adaptation, too little bandwidth means arbitrary data is lost (visual noise). Instead the application adapts: it changes the stream so that less data is sent. Scaling does this at the source; filtering applies scaling at nodes on the path, so each receiver gets the quality its bandwidth allows.",
            "points": ["Scaling: a monitor at the target sends scale-down messages to a scaler at the source when it sees delay.",
                       "Video scaling: temporal (frame rate), spatial (pixels per frame), quality/SNR (high frequencies), amplitude (colour depth), colour space (e.g. grey scale).",
                       "H.264 with the SVC extension combines several scaling dimensions.",
                       "Media distribution: content replication (CDN, mirroring), application-level multicast, P2P streaming, network filtering."],
            "scene": "L11-network-filtering",
            "steps": [],
        },
    ],
    "remember": [
        "Discrete media (text, images) are time independent; continuous media (audio, video) have an implicit time dimension.",
        "QoS negotiation parameters: bandwidth, latency, loss rate. Jitter belongs to the timeliness category.",
        "Leaky bucket eliminates bursts; token bucket allows bursts up to the bucket size.",
        "Scaling happens at the source of the stream; filtering applies scaling at each relevant node on the path to the receivers.",
        "Best effort: no minimum quality (web browsing, messaging); guaranteed: required bandwidth, latency and jitter are met (video conferencing, gaming).",
    ],
}


def scenes():
    out = {}

    # --- admission control on a 10 Mbit/s link (1 Mbit/s = 45 px) ---
    s = Scene()
    s.text(380, 30, "QoS manager: link of 10 Mbit/s", 18)
    s.box(150, 160, 450, 56, container=True)
    s.text(150, 222, "0", 15, GRAY); s.text(600, 222, "10", 15, GRAY)
    s.box(150, 160, 180, 56, "A 4", "blue", fs=18, step=1)
    s.text(150, 250, "1 A asks 4: admitted, 6 left", 16, GREEN, align="left", step=1)
    s.box(330, 160, 135, 56, "B 3", "violet", fs=18, step=2)
    s.text(150, 276, "2 B asks 3: admitted, 3 left", 16, GREEN, align="left", step=2)
    s.box(465, 96, 225, 44, "C asks 5", "red", fs=16, dashed=True, step=3)
    s.text(150, 302, "3 C asks 5: only 3 left", 16, RED, align="left", step=3)
    s.box(465, 160, 135, 56, "C 3", "green", fs=18, step=4)
    s.text(150, 328, "4 negotiate: C accepts 3, admitted", 16, GREEN, align="left", step=4)
    s.box(625, 166, 110, 44, "D asks 2", "red", fs=15, dashed=True, step=5)
    s.text(150, 354, "5 D asks 2: nothing left, rejected", 16, RED, align="left", step=5)
    out["L11-admission-control"] = s

    # --- playout buffer: x = 110 + 3.6 * t(ms) ---
    def x(t): return 110 + 3.6 * t
    s = Scene()
    s.text(50, 60, "sent", 16, GRAY); s.text(50, 150, "arrives", 16, GRAY); s.text(50, 250, "played", 16, GRAY)
    for i, t in enumerate([0, 20, 40, 60, 80]): s.circle(x(t), 70, 13, str(i + 1), "blue", fs=15, step=1)
    for i, t in enumerate([30, 65, 75, 115, 125]): s.circle(x(t), 160, 13, str(i + 1), "yellow", fs=15, step=2)
    s.text(390, 184, "waiting in the playout buffer", 15, GRAY, step=3)
    for i, t in enumerate([70, 90, 110, 130, 150]): s.circle(x(t), 260, 13, str(i + 1), "green", fs=15, step=4)
    s.text(50, 280, "D = 70 ms", 15, GREEN, step=4)
    s.arrow(110, 305, 730, 305)
    for t, lab in [(0, "0 ms"), (50, "50"), (100, "100"), (150, "150")]: s.text(x(t), 312, lab, 15, GRAY)
    s.text(400, 345, "with D = 50 ms, packet 4 (115 ms) misses its 110 ms slot: gap", 15, RED, step=5)
    out["L11-playout-buffer"] = s

    # --- traffic shaping: leaky bucket vs token bucket (1 packet = 35 px, bars stand on y = 300) ---
    s = Scene()
    s.box(10, 10, 360, 360, dashed=True, container=True)
    s.text(190, 20, "leaky bucket", 18); s.text(190, 46, "out: 2 per tick", 15, GRAY)
    s.box(30, 90, 60, 210, "6", "gray", fs=18, step=1)
    for bx in (130, 210, 290): s.box(bx, 230, 60, 70, "2", "blue", fs=18, step=2)
    for cx, lab in [(60, "burst"), (160, "t1"), (240, "t2"), (320, "t3")]: s.text(cx, 310, lab, 15, GRAY)
    s.box(390, 10, 360, 360, dashed=True, container=True)
    s.text(570, 20, "token bucket", 18); s.text(570, 46, "2 tokens per tick, max 4", 15, GRAY)
    s.text(570, 72, "same burst of 6", 15, GRAY, step=1)
    s.box(410, 160, 60, 140, "4", "yellow", fs=18, step=3)
    s.box(510, 160, 60, 140, "4", "blue", fs=18, step=4)
    s.box(590, 230, 60, 70, "2", "blue", fs=18, step=5)
    for cx, lab in [(440, "tokens"), (540, "t1"), (620, "t2"), (700, "t3")]: s.text(cx, 310, lab, 15, GRAY)
    out["L11-traffic-shaping"] = s

    # --- network filtering in a distribution tree ---
    s = Scene()
    s.text(210, 40, "scaling at nodes on the path", 16, GRAY)
    s.box(10, 150, 150, 56, "source\nrate 25, colour", "blue", fs=16)
    s.box(220, 150, 110, 56, "filter", "violet", fs=18)
    s.box(390, 240, 110, 56, "filter", "violet", fs=18)
    s.box(570, 30, 180, 56, "high bw\nrate 25, colour", "green", fs=16)
    s.box(570, 190, 180, 56, "medium bw\nrate 10, colour", "green", fs=16)
    s.box(570, 300, 180, 56, "low bw\nrate 10, grey", "green", fs=16)
    s.arrow(162, 178, 218, 178)
    s.arrow(332, 165, 568, 58)
    s.arrow(310, 208, 400, 238)
    s.arrow(502, 255, 568, 218)
    s.arrow(502, 282, 568, 320)
    out["L11-network-filtering"] = s
    return out
