import { mutation, query, MutationCtx } from "./_generated/server";
import { v, ConvexError } from "convex/values";
import { Doc } from "./_generated/dataModel";

// Short codes without look-alike characters (no 0/O, 1/I/L).
const ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789";
const CODE_LENGTH = 5;
const MAX_PLAYERS = 12;
const MAX_DECK = 300;
const ROOM_TTL_MS = 3 * 24 * 60 * 60 * 1000;

const cleanName = (name: string) => name.trim().slice(0, 20) || "Player";
const normalise = (code: string) => code.trim().toUpperCase();

function checkDeck(deck: string[]) {
  if (deck.length === 0 || deck.length > MAX_DECK) throw new ConvexError("A round needs between 1 and 300 cards.");
  if (deck.some((id) => id.length > 40)) throw new ConvexError("Unknown card.");
}

async function findRoom(ctx: MutationCtx, code: string): Promise<Doc<"rooms">> {
  const room = await ctx.db.query("rooms").withIndex("by_code", (q) => q.eq("code", normalise(code))).unique();
  if (!room) throw new ConvexError("No room with that code. Check the code, or create a new room.");
  return room;
}

export const get = query({
  args: { code: v.string() },
  handler: async (ctx, { code }) =>
    await ctx.db.query("rooms").withIndex("by_code", (q) => q.eq("code", normalise(code))).unique(),
});

export const create = mutation({
  args: { playerId: v.string(), name: v.string(), deck: v.array(v.string()) },
  handler: async (ctx, { playerId, name, deck }) => {
    checkDeck(deck);
    // Tidy up rooms nobody has touched for a few days.
    const stale = await ctx.db.query("rooms").withIndex("by_updated", (q) => q.lt("updatedAt", Date.now() - ROOM_TTL_MS)).take(20);
    for (const room of stale) await ctx.db.delete(room._id);

    let code = "";
    for (let attempt = 0; attempt < 20 && !code; attempt++) {
      const candidate = Array.from({ length: CODE_LENGTH }, () => ALPHABET[Math.floor(Math.random() * ALPHABET.length)]).join("");
      const taken = await ctx.db.query("rooms").withIndex("by_code", (q) => q.eq("code", candidate)).unique();
      if (!taken) code = candidate;
    }
    if (!code) throw new ConvexError("Could not find a free room code. Try again.");

    await ctx.db.insert("rooms", {
      code,
      players: [{ id: playerId, name: cleanName(name) }],
      deck, i: 0, flipped: false, turn: 0,
      scores: [{ id: playerId, g: 0, m: 0, b: 0 }],
      log: [], status: "playing", rev: 1, updatedAt: Date.now(),
    });
    return code;
  },
});

export const join = mutation({
  args: { code: v.string(), playerId: v.string(), name: v.string() },
  handler: async (ctx, { code, playerId, name }) => {
    const room = await findRoom(ctx, code);
    const players = room.players.slice();
    const scores = room.scores.slice();
    const existing = players.findIndex((p) => p.id === playerId);
    if (existing >= 0) {
      players[existing] = { id: playerId, name: cleanName(name) }; // rejoining, maybe with a new name
    } else {
      if (players.length >= MAX_PLAYERS) throw new ConvexError("This room is full (12 players).");
      players.push({ id: playerId, name: cleanName(name) });
      if (!scores.some((s) => s.id === playerId)) scores.push({ id: playerId, g: 0, m: 0, b: 0 });
    }
    await ctx.db.patch(room._id, { players, scores, rev: room.rev + 1, updatedAt: Date.now() });
    return room.code;
  },
});

export const leave = mutation({
  args: { code: v.string(), playerId: v.string() },
  handler: async (ctx, { code, playerId }) => {
    const room = await findRoom(ctx, code);
    const at = room.players.findIndex((p) => p.id === playerId);
    if (at < 0) return;
    const players = room.players.filter((p) => p.id !== playerId);
    if (players.length === 0) return await ctx.db.delete(room._id);
    // Keep the same person answering if possible.
    let turn = room.turn;
    if (at < turn) turn -= 1;
    if (turn >= players.length) turn = 0;
    await ctx.db.patch(room._id, { players, turn, rev: room.rev + 1, updatedAt: Date.now() });
  },
});

// Every change to the round goes through here. `rev` is the version the
// player was looking at; if someone else acted first, the action is dropped
// so a double click on two Macs can't grade the same card twice.
export const act = mutation({
  args: {
    code: v.string(),
    rev: v.number(),
    type: v.union(v.literal("flip"), v.literal("unflip"), v.literal("grade"), v.literal("end"), v.literal("newRound"), v.literal("passTurn")),
    g: v.optional(v.union(v.literal("g"), v.literal("m"), v.literal("b"))),
    deck: v.optional(v.array(v.string())),
  },
  handler: async (ctx, { code, rev, type, g, deck }) => {
    const room = await findRoom(ctx, code);
    if (rev !== room.rev) return false;
    const now = Date.now();
    const bump = { rev: room.rev + 1, updatedAt: now };

    if (type === "flip") {
      if (room.status !== "playing" || room.flipped) return false;
      await ctx.db.patch(room._id, { flipped: true, ...bump });
    } else if (type === "unflip") {
      if (room.status !== "playing" || !room.flipped) return false;
      await ctx.db.patch(room._id, { flipped: false, ...bump });
    } else if (type === "grade") {
      if (room.status !== "playing" || !room.flipped || !g) return false;
      const who = room.players[room.turn]?.id ?? room.players[0].id;
      const scores = room.scores.map((s) => (s.id === who ? { ...s, [g]: s[g] + 1 } : s));
      const log = [...room.log, { card: room.deck[room.i], g, who }];
      const i = room.i + 1;
      await ctx.db.patch(room._id, {
        scores, log, i, flipped: false,
        turn: (room.turn + 1) % room.players.length,
        status: i >= room.deck.length ? "done" : "playing",
        ...bump,
      });
    } else if (type === "passTurn") {
      if (room.status !== "playing" || room.flipped) return false;
      await ctx.db.patch(room._id, { turn: (room.turn + 1) % room.players.length, ...bump });
    } else if (type === "end") {
      await ctx.db.patch(room._id, { status: "done", ...bump });
    } else if (type === "newRound") {
      if (!deck) return false;
      checkDeck(deck);
      await ctx.db.patch(room._id, {
        deck, i: 0, flipped: false, status: "playing", log: [],
        scores: room.players.map((p) => ({ id: p.id, g: 0, m: 0, b: 0 })),
        ...bump,
      });
    }
    return true;
  },
});
