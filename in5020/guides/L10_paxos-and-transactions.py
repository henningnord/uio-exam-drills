"""Study guide: L10 Paxos and distributed transactions (2PC)."""
from excal import Scene, GRAY, RED, BLUE, GREEN

GUIDE = {
    "topic": "paxos-transactions",
    "summary": "Paxos lets a group of processes agree on one value even if some of them fail, and is the building block behind services such as Google Chubby and Zookeeper (locks, leader election, replicated logs). Distributed transactions need a different kind of agreement: all servers touched by a transaction must either commit or abort, which the two-phase commit protocol (2PC) achieves with a coordinator.",
    "sections": [
        {
            "title": "Basic Paxos: one successful round",
            "text": "A proposer takes a client request and tries to get it agreed on; acceptors vote on proposals and record the result; learners act on the agreed value. Every proposal carries a timestamp T = {N, id}, where N is an increasing sequence number and id the proposer's id, so proposals can always be ordered. To make progress, Paxos needs a distinguished proposer, the leader.",
            "points": ["Phase 1: Prepare(T) and Promise. Phase 2: Accept(v, T) and Accepted.",
                       "An acceptor ignores a Prepare whose T is ≤ any timestamp it has already received; otherwise it promises to ignore all future proposals with timestamp ≤ T.",
                       "The proposer only needs replies from a quorum; with a majority quorum, any minority of acceptors may fail.",
                       "Multi-Paxos runs one instance per log entry; with a stable leader, phase 1 is skipped."],
            "scene": "L10-paxos-basic",
            "steps": [
                "Proposer p sends Prepare({1,p}) to the acceptors.",
                "The acceptors have seen no higher timestamp, so they reply Promise({1,p}, null): null because none has accepted anything yet.",
                "With promises from a majority and no earlier value reported, p may choose its own value v and sends Accept(v, {1,p}).",
                "Each acceptor has not promised anything above {1,p}, so it accepts and sends Accepted(v, {1,p}) to the proposer and to every learner.",
                "The learner hears the same value from a quorum (2 of 3 acceptors), so it acts on v and replies to the client.",
            ],
        },
        {
            "title": "Paxos: reusing an accepted value",
            "text": "A Promise carries the timestamp and value of the proposal the acceptor accepted most recently, or null. If any promise carries a value, the proposer must give up its own wish and use the value with the highest timestamp. This is what keeps a value that may already be chosen from being overwritten.",
            "points": ["Two different values can be accepted by single acceptors, but only one can be accepted by a quorum.",
                       "Timestamps are compared on N first, then on proposer id (the slides use {1,p} and {1,q}; here N differs to keep it simple).",
                       "An acceptor accepts Accept(v, T) if and only if it has not promised any timestamp > T.",
                       "Dueling proposers can keep pre-empting each other; in practice this becomes exponentially unlikely."],
            "scene": "L10-paxos-reuse",
            "steps": [
                "p, holding promises for {1,p}, sends Accept(v, {1,p}): A1 accepts it, the copy to A2 is lost, and p crashes.",
                "q times out and sends Prepare({2,q}) to A2 and A3, which both reply Promise({2,q}, null) because neither has accepted anything.",
                "q is free to propose its own value u; A2 and A3 accept ({2,q}, u), so u is now accepted by a quorum, and then q crashes.",
                "p recovers and sends Prepare({3,p}) to A1 and A3: A1 reports ({1,p}, v) and A3 reports ({2,q}, u) in their promises.",
                "p must use the value with the highest timestamp, {2,q}, so it sends Accept(u, {3,p}) and the agreed value stays u.",
            ],
        },
        {
            "title": "Two-phase commit (2PC)",
            "text": "A distributed transaction touches several servers, and atomic commit requires that either all of them commit or all abort. The coordinator (usually the first server the client contacted) first asks everyone whether they can commit, and only then tells them the decision.",
            "points": ["Phase one (agreement): CanCommit?(T); a server answering Yes must later commit if told to, but cannot commit on its own.",
                       "A server may abort unilaterally (vote No), but never commit unilaterally; one No means abort for everyone.",
                       "Phase two (execution): DoCommit(T) if all voted Yes, otherwise AbortTransaction(T); servers confirm with HaveCommitted(T).",
                       "Recovery: a Ready coordinator aborts, a Ready participant asks GetDecision(T); Performed is a coordinator-only state."],
            "scene": "L10-2pc",
            "steps": [
                "The client closes the transaction, so the coordinator enters Ready to commit and sends CanCommit?(T).",
                "The participant can commit, votes Yes and enters Ready to commit, where it is uncertain about the outcome.",
                "All votes (including the coordinator's own) are Yes, so the coordinator commits and sends DoCommit(T).",
                "The participant commits, sends HaveCommitted(T), and the coordinator moves to Performed.",
            ],
        },
        {
            "title": "When 2PC blocks",
            "text": "A participant in Ready has promised to obey the coordinator, so if the coordinator disappears it must find out the state of the other participants. Whether it can finish depends on what the others know; blocking happens only when every remaining participant is in Ready.",
            "points": ["Some participant has not voted Yes yet (or has aborted): everyone can safely abort.",
                       "Some participant already got the decision: everyone can follow it.",
                       "All remaining participants are Ready: nobody knows the decision, so all wait for the coordinator (blocking).",
                       "3PC blocks in fewer cases but costs more in normal operation; with network partitions blocking is unavoidable."],
            "scene": "L10-2pc-blocking",
            "steps": [
                "The coordinator is in Ready to commit and sends CanCommit?(T) to P1, P2 and P3.",
                "P1 and P2 vote Yes and become Ready (uncertain); P3 has not voted yet.",
                "The coordinator crashes before sending any decision.",
                "The uncertain participants check the others' state: P3 has not voted Yes, so it can abort, and commit cannot have been decided, so all abort.",
                "Had P3 also been Ready, no remaining participant would know the outcome, and 2PC would block until the coordinator recovers.",
            ],
        },
    ],
    "remember": [
        "A Promise includes the timestamp (and value) of the previously accepted proposal, if the acceptor has accepted one.",
        "An acceptor ignores a Prepare with T ≤ any timestamp it has received; it accepts Accept(v, T) unless it has promised a timestamp > T.",
        "The proposer must use the previously accepted value with the highest timestamp; only with no reported value may it choose its own.",
        "Coordinator failure in Ready to commit does not always block 2PC: it depends on the state of the other participants.",
        "Servers may abort unilaterally but never commit unilaterally; 2PC is the most widely used commit protocol.",
    ],
}


def scenes():
    out = {}

    # --- Basic Paxos: proposer | acceptors | learner, client ---
    s = Scene()
    s.box(10, 60, 120, 270, "proposer p", "blue", fs=18)
    s.box(320, 20, 130, 350, dashed=True, container=True); s.text(385, 30, "acceptors", 16, GRAY)
    for i, n in enumerate(["A1", "A2", "A3"]):
        s.box(340, 70 + i * 100, 90, 60, n, "yellow", fs=18)
    s.box(630, 60, 120, 60, "learner", "green", fs=18)
    s.box(630, 270, 120, 60, "client", fs=18)
    s.arrow(132, 100, 318, 100, "1 Prepare({1,p})", fs=15, step=1)
    s.arrow(318, 160, 132, 160, "2 Promise({1,p},null)", fs=15, dashed=True, step=2)
    s.arrow(132, 220, 318, 220, "3 Accept(v,{1,p})", fs=15, step=3)
    s.arrow(318, 290, 132, 290, "4 Accepted(v,{1,p})", fs=15, dashed=True, step=4)
    s.arrow(452, 90, 628, 90, "4 Accepted(v,{1,p})", fs=15, dashed=True, step=4)
    s.text(690, 140, "2 of 3 agree", 15, GREEN, step=5)
    s.arrow(690, 166, 690, 268, "5 reply", fs=15, lx=-40, ly=-10, step=5)
    out["L10-paxos-basic"] = s

    # --- Paxos: proposer must reuse the value with the highest timestamp ---
    s = Scene()
    cols = [(190, "p: {1,p}, wants v"), (420, "q: {2,q}, wants u"), (650, "p again: {3,p}")]
    for cx, h in cols: s.text(cx, 10, h, 16, GRAY)
    rows = {"A1": 50, "A2": 150, "A3": 250}
    for n, y in rows.items(): s.box(0, y, 70, 80, n, "yellow", fs=18)
    def cell(col, row, line, txt, step, color="#1e1e1e"):
        s.text(cols[col][0], rows[row] + 12 + line * 30, txt, 15, color, step=step)
    cell(0, "A1", 0, "accepts ({1,p}, v)", 1, BLUE)
    cell(0, "A2", 0, "Accept lost", 1, GRAY)
    s.text(190, 340, "p crashes", 15, RED, step=1)
    cell(1, "A2", 0, "Promise({2,q},null)", 2)
    cell(1, "A3", 0, "Promise({2,q},null)", 2)
    cell(1, "A2", 1, "accepts ({2,q}, u)", 3, BLUE)
    cell(1, "A3", 1, "accepts ({2,q}, u)", 3, BLUE)
    cell(2, "A1", 0, "Promise: ({1,p}, v)", 4)
    cell(2, "A3", 0, "Promise: ({2,q}, u)", 4)
    s.text(420, 340, "u accepted by a quorum", 15, GREEN, step=3)
    s.text(650, 340, "highest is {2,q}: use u", 15, RED, step=5)
    cell(2, "A1", 1, "accepts ({3,p}, u)", 5, BLUE)
    cell(2, "A3", 1, "accepts ({3,p}, u)", 5, BLUE)
    out["L10-paxos-reuse"] = s

    # --- 2PC with one participant (time runs downwards) ---
    s = Scene()
    s.box(110, 10, 180, 46, "coordinator", "blue", fs=18)
    s.box(470, 10, 180, 46, "participant", "green", fs=18)
    s.line(200, 58, 200, 372, dashed=True, color=GRAY); s.line(560, 58, 560, 372, dashed=True, color=GRAY)
    s.arrow(202, 110, 558, 110, "1 CanCommit?(T)", fs=15, step=1)
    s.text(95, 96, "Ready to commit", 15, step=1); s.text(95, 116, "(waits for replies)", 15, GRAY, step=1)
    s.arrow(558, 180, 202, 180, "2 Yes", fs=15, dashed=True, step=2)
    s.text(665, 166, "Ready to commit", 15, step=2); s.text(665, 186, "(uncertainty)", 15, GRAY, step=2)
    s.arrow(202, 250, 558, 250, "3 DoCommit(T)", fs=15, step=3)
    s.text(95, 240, "Committed", 15, GREEN, step=3)
    s.arrow(558, 330, 202, 330, "4 HaveCommitted(T)", fs=15, dashed=True, step=4)
    s.text(665, 270, "Committed", 15, GREEN, step=4)
    s.text(95, 320, "Performed", 15, GREEN, step=4)
    out["L10-2pc"] = s

    # --- 2PC blocking: coordinator fails ---
    s = Scene()
    s.box(10, 20, 160, 340, "", "blue", container=True)
    s.text(90, 34, "coordinator", 17)
    s.text(90, 70, "Ready to commit", 15, step=1)
    s.text(90, 180, "crashed", 18, RED, step=3)
    ps = {"P1": 20, "P2": 150, "P3": 280}
    for n, y in ps.items(): s.box(470, y, 120, 80, n, "green", fs=18)
    for n, y in ps.items():
        s.arrow(172, y + 22, 468, y + 22, "1 CanCommit?(T)" if n == "P1" else "", fs=15, step=1)
    for n in ["P1", "P2"]:
        y = ps[n]
        s.arrow(468, y + 60, 172, y + 60, "2 Yes", fs=15, dashed=True, step=2)
    s.text(675, 32, "Ready (uncertain)", 15, step=2); s.text(675, 162, "Ready (uncertain)", 15, step=2)
    s.text(675, 292, "not voted yet", 15, GRAY, step=2)
    s.arrow(530, 232, 530, 278, "4 state?", fs=15, lx=50, ly=-10, step=4)
    s.text(675, 322, "aborts", 15, RED, step=4)
    s.text(675, 62, "aborts", 15, RED, step=4); s.text(675, 192, "aborts", 15, RED, step=4)
    s.box(190, 316, 260, 60, "if all were Ready:\nblocked until C recovers", "red", fs=15, step=5)
    out["L10-2pc-blocking"] = s
    return out
