import { defineSchema, defineTable } from "convex/server";
import { v } from "convex/values";

// One live quiz room. Every player's page subscribes to the same document,
// so the current card, whose turn it is and the scores stay in sync.
export default defineSchema({
  rooms: defineTable({
    code: v.string(), // short join code, e.g. "K7QP2"
    players: v.array(v.object({ id: v.string(), name: v.string() })),
    deck: v.array(v.string()), // card ids, in play order
    i: v.number(), // index of the current card
    flipped: v.boolean(),
    turn: v.number(), // index into players: who answers the current card
    scores: v.array(v.object({ id: v.string(), g: v.number(), m: v.number(), b: v.number() })),
    log: v.array(v.object({ card: v.string(), g: v.string(), who: v.string() })),
    status: v.union(v.literal("playing"), v.literal("done")),
    rev: v.number(), // bumped on every change; stale actions are ignored
    updatedAt: v.number(),
  }).index("by_code", ["code"]).index("by_updated", ["updatedAt"]),
});
