"""Study guide: L06 Data replication (consistency, active, passive and quorum-based replication, group communication)."""
from excal import Scene, GRAY, RED, BLUE, GREEN

GUIDE = {
    "topic": "replication",
    "summary": "Replication keeps copies of data on several servers to get better performance (parallel processing, copies close to clients) and better availability despite failures. The price is complexity and consistency: the copies must be kept in step. The lecture covers update propagation, sequential consistency, active, passive and quorum-based replication, and the group communication (membership, view synchrony, ordered delivery) that active replication relies on.",
    "sections": [
        {
            "title": "Why replicate, and what consistency means",
            "text": "Replicas improve performance and availability: if each server fails with a 5% chance in some period, two independent servers give 99.75% availability. The cost is keeping the copies consistent while updates propagate. An execution is sequentially consistent if one sequential order of all operations, respecting each client's own order, explains every result, as if there were a single non-replicated copy.",
            "points": ["Push: a replica sends the new data or the update operation to the others; pull: a replica asks another for its newest data.",
                       "Pushing updates (operations) saves traffic but needs deterministic operations.",
                       "Ideal consistency: behaviour indistinguishable from one non-replicated copy.",
                       "Consistency, efficiency and simplicity pull against each other (the triangle)."],
            "scene": "L06-seq-consistency",
            "steps": [],
        },
        {
            "title": "Active replication",
            "text": "In active replication (a replicated state machine) every replica receives the same requests in the same order and executes all of them. It needs deterministic operations and a group communication layer that gives total-order multicast and view synchrony.",
            "points": ["Benefits: any replica can answer with up-to-date data, and fail-over is immediate.",
                       "Limits: every replica does the same work, and operations must be deterministic.",
                       "View synchrony: processes deliver views and messages in the same sequence; if two processes deliver m, they do so in the same view.",
                       "Delivery orderings: FIFO (per sender), causal (happened-before), total (same order everywhere)."],
            "scene": "L06-active",
            "steps": [
                "Requests A and B from two clients reach two front ends at about the same time.",
                "Total-order multicast delivers A and B to every replica in the same order: A, then B.",
                "Every replica executes A, then B; since operations are deterministic, all reach the same state.",
                "Replicas reply, and each front end passes a reply (for example the first) back to its client.",
                "If a replica crashes, the others keep answering, so fail-over is immediate.",
            ],
        },
        {
            "title": "Passive (primary-backup) replication",
            "text": "One server, the primary, executes all updates and sends them on to the backups, eagerly or lazily. Operations need not be deterministic and there is less traffic in normal operation, but recovery after a primary crash is slower and recent updates may be lost.",
            "points": ["Cold backup: the primary checkpoints to stable storage; the backup is started only on failure (slowest, cheapest).",
                       "Warm backup: the backup is partly alive; faster, but may replay or lose the last updates.",
                       "Hot standby: the backup is up and constantly updated with the primary's state.",
                       "Backups may answer reads only if stale results are acceptable."],
            "scene": "L06-passive",
            "steps": [
                "The client's write goes through the front end to the primary.",
                "The primary executes the write and updates its own state.",
                "The primary sends the update to both backups (eagerly here, before replying).",
                "The primary replies through the front end to the client.",
                "The primary crashes; a backup takes over as the new primary and the front end sends requests there.",
            ],
        },
        {
            "title": "Quorum-based replication",
            "text": "Used with updates that replace the whole value. A write is performed on a write quorum and a read is sent to a read quorum, typically majorities. Replies carry a version number with the value, and the client keeps the highest version, which is the latest because every read quorum overlaps every write quorum.",
            "points": ["General rule: any two write quorums intersect, and every read quorum intersects every write quorum.",
                       "Counting form for N replicas: N_W > N/2 and N_R + N_W > N.",
                       "Replicas that missed a write do no harm: the version number shows they are old."],
            "scene": "L06-quorum",
            "steps": [
                "The writer stores x = 9 as version 2 on a write quorum of 3 of the 5 replicas: R1, R2, R3.",
                "Later a reader asks a read quorum of 3 replicas: R3, R4, R5.",
                "R4 and R5 answer v1 (x = 3) but R3 answers v2 (x = 9), so the reader keeps the highest version: x = 9.",
                "This always works: any two majorities of 5 replicas share at least one replica, here R3.",
            ],
        },
    ],
    "remember": [
        "Replication is for availability and for performance (lower latency, less traffic, parallel processing); two servers failing independently with 5% chance give 1 − 0.05² = 99.75%.",
        "Active: every replica executes every request in the same total order, so operations must be deterministic. Passive: only the primary executes, so no determinism is needed, but recovery is slower.",
        "Sequential consistency needs one interleaving that respects each client's program order; seeing y's later deposit but not x's earlier one breaks it.",
        "Quorums: read and write quorums must intersect (e.g. majorities), and the reply with the highest version wins.",
        "View synchrony: if p delivers m in view v and q does not, q is not in the next view p delivers.",
    ],
}


def scenes():
    out = {}

    # Slide example: not sequentially consistent (subscript = replica used)
    s = Scene()
    s.text(190, 14, "client 1", 18); s.text(580, 14, "client 2", 18)
    s.box(60, 50, 260, 50, "depositB(x, 100)", "blue", fs=18)
    s.box(60, 170, 260, 50, "depositA(y, 100)", "blue", fs=18)
    s.box(440, 50, 280, 50, "balanceA(y) → 100", "green", fs=18)
    s.box(440, 170, 280, 50, "balanceA(x) → 0", "red", fs=18)
    s.arrow(190, 102, 190, 168); s.arrow(580, 102, 580, 168)
    s.arrow(322, 190, 438, 80, dashed=True, color=GRAY)
    s.text(380, 244, "client 2 sees the later deposit on y ...", 16)
    s.text(380, 270, "... so it must also see the earlier deposit on x", 16)
    s.text(380, 306, "x → 0 fits no single order: not sequentially consistent", 16, RED)
    s.text(380, 342, "A, B = the replica that served the call", 15, GRAY)
    out["L06-seq-consistency"] = s

    # Active replication: total-order multicast to all replicas
    s = Scene()
    s.box(20, 90, 150, 50, "front end", fs=18); s.box(590, 90, 150, 50, "front end", fs=18)
    s.box(250, 90, 260, 50, "total-order multicast", "violet", fs=17)
    for x in (30, 295, 560): s.box(x, 250, 170, 50, f"replica {(x - 30) // 265 + 1}", "green", fs=18)
    s.arrow(172, 115, 248, 115, "A", ly=-26, step=1); s.arrow(588, 115, 512, 115, "B", ly=-26, step=1)
    s.arrow(330, 142, 115, 248, step=2); s.arrow(380, 142, 380, 248, "A, then B", lx=52, ly=-12, step=2)
    s.arrow(430, 142, 645, 248, step=2)
    s.text(380, 316, "each replica runs A, then B: same state", 16, GREEN, step=3)
    s.arrow(60, 248, 60, 142, dashed=True, color=BLUE, step=4); s.arrow(700, 248, 700, 142, dashed=True, color=BLUE, step=4)
    s.line(295, 250, 465, 300, color=RED, sw=3, step=5); s.line(295, 300, 465, 250, color=RED, sw=3, step=5)
    out["L06-active"] = s

    # Passive (primary-backup) replication with fail-over
    s = Scene()
    s.box(10, 150, 110, 50, "client", fs=18); s.box(165, 150, 140, 50, "front end", fs=18)
    s.box(390, 150, 150, 56, "primary", "blue", fs=18)
    s.box(600, 60, 140, 50, "backup", "gray", fs=18); s.box(600, 270, 140, 50, "backup", "gray", fs=18)
    s.arrow(122, 165, 163, 165, step=1); s.arrow(307, 165, 388, 165, "1 write", ly=-26, step=1)
    s.text(465, 222, "2 executes write", 16, BLUE, step=2)
    s.arrow(520, 148, 598, 88, "3 update", lx=60, ly=6, step=3)
    s.arrow(520, 208, 598, 290, "3 update", lx=-60, ly=6, step=3)
    s.arrow(388, 192, 307, 192, "4 reply", ly=6, dashed=True, step=4); s.arrow(163, 192, 122, 192, dashed=True, step=4)
    s.line(390, 150, 540, 206, color=RED, sw=3, step=5); s.line(390, 206, 540, 150, color=RED, sw=3, step=5)
    s.text(670, 28, "5 new primary", 16, GREEN, step=5)
    s.arrow(240, 148, 598, 74, dashed=True, color=GREEN, step=5)
    out["L06-passive"] = s

    # Quorum-based replication: N = 5, majorities of 3
    s = Scene()
    s.box(15, 120, 437, 160, dashed=True, container=True, col="green", step=1)["backgroundColor"] = "transparent"
    s.text(130, 252, "write quorum (3)", 16, GREEN, step=1)
    s.box(308, 128, 437, 160, dashed=True, container=True, col="blue", step=2)["backgroundColor"] = "transparent"
    s.text(640, 258, "read quorum (3)", 16, BLUE, step=2)
    xs = [30, 175, 320, 465, 610]
    for i, x in enumerate(xs): s.box(x, 150, 120, 50, f"R{i + 1}: v1, x=3", fs=16)
    s.text(130, 30, "writer", 18, GREEN, step=1)
    for x in xs[:3]:
        s.arrow(130, 56, x + 60 - (15 if x == 320 else 0), 148, color=GREEN, step=1)
        s.text(x + 60, 210, "→ v2, x=9", 16, GREEN, step=1)
    s.text(630, 30, "reader", 18, BLUE, step=2)
    for x in xs[2:]: s.arrow(630, 56, x + 60 + (15 if x == 320 else 0), 148, color=BLUE, step=2)
    s.text(380, 300, "replies: R3 v2, R4 v1, R5 v1 → reader keeps v2: x = 9", 16, step=3)
    s.text(380, 336, "two majorities of 5 always share a replica (here R3)", 16, RED, step=4)
    out["L06-quorum"] = s
    return out
