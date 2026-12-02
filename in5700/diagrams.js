// Excalidraw diagram sources for the IN5700 flashcards.
// Each diagram is a list of Excalidraw "skeleton" elements, rendered by
// tools/render.html with Excalidraw's own exportToSvg. `s` = reveal step:
// 0 = always visible, 1..n = appears at that step of the animation.
// `steps` holds one caption per step; omit it for a static diagram.

const C = {
  ink: '#1e1e1e', blue: '#a5d8ff', green: '#b2f2bb', yellow: '#ffec99', red: '#ffc9c9',
  violet: '#d0bfff', grey: '#e9ecef', orange: '#ffd8a8', teal: '#96f2d7',
  sBlue: '#1971c2', sGreen: '#2f9e44', sRed: '#e03131', sViolet: '#6741d9', sOrange: '#f08c00', sGrey: '#868e96',
};

// Box with a centred label.
function R(id, x, y, w, h, text, o = {}) {
  return {
    type: o.shape || 'rectangle', id, x, y, width: w, height: h,
    backgroundColor: o.bg || 'transparent', fillStyle: o.fill || 'solid',
    strokeColor: o.stroke || C.ink, strokeWidth: o.sw || 2, roughness: 1,
    strokeStyle: o.dashed ? 'dashed' : 'solid',
    roundness: o.sharp ? null : { type: 3 },
    label: text ? { text, fontSize: o.fs || 18, strokeColor: o.color || C.ink } : undefined,
    customData: { s: o.s || 0 },
  };
}
// Free text; x,y is the top-left corner.
function T(x, y, text, o = {}) {
  return { type: 'text', x, y, text, fontSize: o.fs || 16, strokeColor: o.color || C.ink,
    textAlign: o.align || 'left', customData: { s: o.s || 0 } };
}
// Arrow from (x1,y1) to (x2,y2) with an optional label.
function A(x1, y1, x2, y2, text, o = {}) {
  return {
    type: 'arrow', x: x1, y: y1, points: [[0, 0], [x2 - x1, y2 - y1]],
    strokeColor: o.stroke || C.ink, strokeWidth: o.sw || 2,
    strokeStyle: o.dashed ? 'dashed' : o.dotted ? 'dotted' : 'solid',
    startArrowhead: o.both ? 'arrow' : null, endArrowhead: o.none ? null : (o.head || 'arrow'),
    label: text ? { text, fontSize: o.fs || 14, strokeColor: o.color || o.stroke || C.ink } : undefined,
    customData: { s: o.s || 0 },
  };
}
// Plain line.
function L(x1, y1, x2, y2, o = {}) { return A(x1, y1, x2, y2, null, { ...o, none: true }); }
// Polyline arrow through absolute points.
function P(pts, o = {}) {
  const [x0, y0] = pts[0];
  return {
    type: 'arrow', x: x0, y: y0, points: pts.map(([x, y]) => [x - x0, y - y0]),
    strokeColor: o.stroke || C.ink, strokeWidth: o.sw || 2,
    strokeStyle: o.dashed ? 'dashed' : 'solid', roundness: null,
    startArrowhead: null, endArrowhead: o.none ? null : 'arrow', customData: { s: o.s || 0 },
  };
}
// Vertical stack of boxes, first label at the bottom.
function STACK(prefix, x, yBottom, w, h, labels, o = {}) {
  return labels.map((t, i) => R(prefix + i, x, yBottom - (i + 1) * (h + 6), w, h, t,
    { fs: o.fs || 15, sharp: true, bg: (o.bgs && o.bgs[i]) || o.bg || C.grey, s: o.s || 0 }));
}
// Sequence diagram: lifelines with headers, messages as horizontal arrows.
function SEQ(lanes, msgs, o = {}) {
  const top = 10, head = 40, row = o.row || 34;
  const els = [];
  lanes.forEach(([id, x, label, bg]) => {
    els.push(R('h_' + id, x - 65, top, 130, head, label, { bg, fs: 16 }));
    els.push(L(x, top + head, x, top + head + 14 + msgs.length * row, { stroke: C.sGrey, dashed: true, sw: 1 }));
  });
  const X = Object.fromEntries(lanes.map(([id, x]) => [id, x]));
  msgs.forEach((m, i) => {
    const y = top + head + 24 + i * row;
    const [from, to, text, kind] = m;
    const s = m[4] || i + 1;
    const x1 = X[from], x2 = X[to];
    if (kind === 'lost') {
      const mid = x1 + (x2 - x1) * 0.8;
      els.push(A(x1, y, mid, y, text, { stroke: C.sRed, dashed: true, head: 'bar', s, fs: 13 }));
      els.push(T(mid + 6, y - 11, '✗ ×3', { color: C.sRed, fs: 16, s }));
    } else {
      const stroke = kind === 'slow' ? C.sOrange : kind === 'fast' ? C.sGreen : C.ink;
      els.push(A(x1, y, x2, y, text, { stroke, s, fs: 13, sw: kind === 'slow' ? 3 : 2 }));
    }
  });
  return els;
}

const DIAGRAMS = {};

// ================= Introduction =================
DIAGRAMS.fogTiers = {
  w: 660, h: 330,
  steps: [
    'Sensors, cameras and cars at the edge produce a constant stream of raw data.',
    'A fog node one hop away (gateway, router, base station) receives it within milliseconds: low latency.',
    'The fog node filters and analyses the data locally and can react at once, e.g. switch an actuator.',
    'Only a small summary goes on to the cloud: less bandwidth used and raw (private) data stays local.',
  ],
  els: [
    R('cloud', 200, 10, 260, 64, 'Cloud data centre', { bg: C.blue, shape: 'ellipse', fs: 17 }),
    T(480, 26, 'far away, huge capacity\n~100 ms round trip', { fs: 14, color: C.sGrey }),
    R('fog', 210, 140, 240, 56, 'Fog node (gateway)', { bg: C.green }),
    T(480, 150, 'one hop away\n~1–10 ms', { fs: 14, color: C.sGrey }),
    R('d1', 30, 262, 130, 50, 'sensor', { bg: C.yellow }),
    R('d2', 265, 262, 130, 50, 'camera', { bg: C.yellow }),
    R('d3', 500, 262, 130, 50, 'car', { bg: C.yellow }),
    A(120, 260, 270, 200, null, { s: 1, stroke: C.sOrange }),
    A(330, 260, 330, 200, 'raw data', { s: 1, stroke: C.sOrange }),
    A(560, 260, 400, 200, null, { s: 1, stroke: C.sOrange }),
    R('fogHi', 204, 134, 252, 68, null, { stroke: C.sGreen, sw: 4, s: 2 }),
    A(210, 180, 70, 258, 'react', { s: 3, stroke: C.sGreen }),
    A(330, 134, 330, 78, 'summary only', { s: 4, stroke: C.sBlue }),
  ],
};

DIAGRAMS.stackServices = {
  w: 660, h: 370,
  els: [
    ...['On-premises', 'IaaS', 'PaaS', 'SaaS'].map((t, c) => T(30 + c * 160, 4, t, { fs: 17 })),
    ...['Networking', 'Storage', 'Servers', 'Virtualisation', 'OS', 'Middleware', 'Runtime', 'Data', 'Application'].flatMap((name, i) => {
      // i counts from the bottom; provider manages layers below the threshold
      const providerUpTo = [-1, 3, 6, 8];
      const y = 30 + (8 - i) * 33;
      return [0, 1, 2, 3].map((col) =>
        R('st' + col + '_' + i, 20 + col * 160, y, 140, 28, name,
          { bg: i <= providerUpTo[col] ? C.blue : C.yellow, fs: 14, sharp: true }));
    }),
    R('lk1', 20, 340, 20, 20, null, { bg: C.yellow, sharp: true }), T(48, 340, 'you manage', { fs: 15 }),
    R('lk2', 200, 340, 20, 20, null, { bg: C.blue, sharp: true }), T(228, 340, 'cloud provider manages', { fs: 15 }),
  ],
};

DIAGRAMS.paradigmHops = {
  w: 740, h: 290,
  els: [
    ...[['IoT devices', C.yellow], ['Access network', C.green], ['Metro network', C.teal], ['Core network / cloud', C.blue]]
      .map(([t, bg], i) => R('z' + i, 10 + i * 180, 10, 170, 40, t, { bg, fs: 15, sharp: true })),
    A(10, 70, 730, 70, 'number of hops from the things →', { fs: 14, stroke: C.sGrey }),
    R('b1', 10, 95, 170, 30, 'Mist computing', { bg: C.yellow, fs: 14 }),
    R('b2', 10, 132, 170, 30, 'MC / MACC', { bg: C.yellow, fs: 14 }),
    R('b3', 190, 95, 170, 30, 'Edge (EC), MEC', { bg: C.green, fs: 14 }),
    R('b4', 190, 132, 170, 30, 'Cloudlet', { bg: C.green, fs: 14 }),
    R('b5', 10, 176, 720, 34, 'Fog computing (FC): anywhere on the continuum, things → cloud', { bg: C.violet, fs: 15 }),
    R('b6', 550, 95, 180, 30, 'MCC', { bg: C.blue, fs: 14 }),
    R('b7', 550, 132, 180, 30, 'Cloud computing', { bg: C.blue, fs: 14 }),
    T(10, 226, 'Fog spans the whole path and also uses the cloud; edge-style\nparadigms stay close to the devices and do not include the cloud.', { fs: 14, color: C.sGrey }),
  ],
};

DIAGRAMS.cloudlet = {
  w: 760, h: 220,
  steps: [
    'A mobile device needs heavy computation (e.g. face recognition) it cannot do well itself.',
    'It offloads to a cloudlet one WiFi hop away: a small, VM-based data centre at the edge. Low latency.',
    'The cloudlet answers quickly; only what really needs the cloud goes over the internet, with much higher latency.',
  ],
  els: [
    R('m', 10, 70, 150, 70, 'Mobile device', { bg: C.yellow }),
    R('cl', 320, 60, 180, 90, 'Cloudlet\n(small VM-based DC)', { bg: C.green, fs: 16 }),
    R('cd', 610, 50, 140, 110, 'Cloud\n(large DC)', { bg: C.blue, shape: 'ellipse' }),
    T(10, 150, 'needs heavy\ncomputation', { fs: 14, color: C.sGrey, s: 1 }),
    A(162, 88, 316, 88, '1 hop, WiFi', { s: 2, stroke: C.sGreen }),
    A(316, 124, 162, 124, 'result: fast', { s: 3, stroke: C.sGreen }),
    A(502, 105, 606, 105, 'internet', { s: 3, stroke: C.sOrange, dashed: true }),
    T(330, 170, 'low latency', { fs: 15, color: C.sGreen, s: 2 }),
    T(610, 170, 'high latency', { fs: 15, color: C.sOrange, s: 3 }),
  ],
};

// ================= Security =================
(() => {
  const left = ['Forgery Attack', 'Collusion Attack', 'DoS Attack', 'Tempering Attack', 'Impersonation Attack', 'Eavesdropping Attack', 'Man-in-the-Middle Attack'];
  const right = ['Data Privacy Leakage', 'Usage Privacy Leakage', 'Identity Privacy Leakage', 'Location Privacy Leakage', 'Other Information Leakage'];
  const els = [R('c', 290, 165, 190, 60, 'Security\n& Privacy', { bg: C.yellow, fs: 18 })];
  left.forEach((t, i) => {
    const y = 20 + i * 52;
    els.push(R('l' + i, 10, y, 200, 34, t, { bg: C.red, fs: 14 }));
    els.push(A(212, y + 17, 288, 180 + (i - 3) * 6, null, { stroke: C.sGrey, sw: 1 }));
  });
  right.forEach((t, i) => {
    const y = 40 + i * 64;
    els.push(R('r' + i, 560, y, 210, 34, t, { bg: C.violet, fs: 14 }));
    els.push(A(558, y + 17, 482, 185 + (i - 2) * 8, null, { stroke: C.sGrey, sw: 1 }));
  });
  [['Spam Attack', 250, 40], ['Sybil Attack', 395, 40], ['Jamming Attack', 250, 320], ['Other Attacks', 395, 320]].forEach(([t, x, y], i) => {
    els.push(R('m' + i, x, y, 130, 34, t, { bg: C.red, fs: 14 }));
    els.push(A(x + 65, y < 100 ? y + 36 : y - 2, x < 300 ? 350 : 420, y < 100 ? 162 : 228, null, { stroke: C.sGrey, sw: 1 }));
  });
  DIAGRAMS.securityThreats = { w: 780, h: 390, els };
})();

// ================= Replication =================
DIAGRAMS.remoteVsMaster = {
  w: 760, h: 300,
  steps: [
    'Remote data access: every read and write goes over the network to one server. No connection means no data.',
    'Master replication: each device keeps its own replica and reads/writes locally, even when disconnected.',
    'When connected, devices sync with the master: upload their updates and download everybody else\'s.',
    'If two devices changed the same item, the master detects the conflict. Some conflicts need the application or user to resolve.',
  ],
  els: [
    T(20, 4, 'Remote data access', { fs: 18, s: 1 }),
    R('srv', 120, 50, 120, 56, 'Server', { bg: C.blue, s: 1 }),
    ...[0, 1, 2].map((i) => R('p' + i, 20 + i * 120, 210, 100, 44, 'phone', { bg: C.yellow, s: 1, fs: 15 })),
    ...[0, 1, 2].map((i) => A(70 + i * 120, 206, 150 + i * 30, 110, i === 1 ? 'read / write' : null, { s: 1, both: true, fs: 13 })),
    L(380, 10, 380, 290, { stroke: C.sGrey, dashed: true, sw: 1 }),
    T(410, 4, 'Master replication', { fs: 18, s: 2 }),
    R('mst', 520, 50, 130, 56, 'Master', { bg: C.green, s: 2 }),
    ...[0, 1, 2].map((i) => R('d' + i, 410 + i * 120, 200, 104, 60, 'device\n+ replica', { bg: C.yellow, s: 2, fs: 15 })),
    ...[0, 1, 2].map((i) => T(430 + i * 120, 266, 'local r/w', { s: 2, fs: 13, color: C.sGrey })),
    ...[0, 1, 2].map((i) => A(462 + i * 120, 196, 555 + i * 30, 110, i === 0 ? 'sync' : null, { s: 3, dashed: true, both: true, stroke: C.sBlue, fs: 13 })),
    T(665, 56, '⚡ conflict\ndetected', { s: 4, color: C.sRed, fs: 15 }),
  ],
};

DIAGRAMS.sessionMW = {
  w: 720, h: 330,
  steps: [
    'The laptop saves version N; server A accepts it, and its write ID goes into the session\'s write-set.',
    'Later the laptop saves version N+1, this time at server B, which has not received N yet.',
    'Without Monotonic Writes: B applies N+1, then anti-entropy delivers N from A, and the old N overwrites N+1.',
    'With Monotonic Writes: before accepting N+1, B must already hold every write in the write-set (N). So N is always applied before N+1.',
  ],
  els: [
    R('lap', 10, 130, 140, 60, 'Laptop\n(session)', { bg: C.yellow }),
    R('sa', 440, 20, 160, 60, 'Server A', { bg: C.blue }),
    R('sb', 440, 240, 160, 60, 'Server B', { bg: C.blue }),
    A(152, 140, 436, 56, 'save v.N', { s: 1 }),
    T(10, 40, 'write-set = { N }', { s: 1, fs: 16, color: C.sViolet }),
    A(152, 180, 436, 268, 'save v.N+1', { s: 2 }),
    A(520, 84, 520, 236, 'anti-entropy:\nN arrives late', { s: 3, stroke: C.sRed, dashed: true }),
    T(606, 250, 'N+1 lost ✗', { s: 3, color: C.sRed, fs: 16 }),
    T(150, 268, 'MW check at B:\n"do I have N?"', { s: 4, color: C.sGreen, fs: 15 }),
    T(606, 280, 'N → N+1 ✓', { s: 4, color: C.sGreen, fs: 16 }),
  ],
};

DIAGRAMS.monotonicReads = {
  w: 720, h: 300,
  steps: [
    'The scheduler added a meeting (write W1). Server A has received it, server B not yet.',
    'Refresh 1 reads from A: the meeting shows, and W1 goes into the session\'s read-set.',
    'Refresh 2 reads from B. Without a guarantee the meeting disappears, since B lacks W1.',
    'With Monotonic Reads, the session only reads from a server whose database contains the read-set, so the meeting stays.',
  ],
  els: [
    R('app', 10, 115, 150, 64, 'Calendar app', { bg: C.yellow }),
    R('sa', 460, 20, 180, 64, 'Server A\nhas W1', { bg: C.blue, fs: 16 }),
    R('sb', 460, 210, 180, 64, 'Server B\nno W1 yet', { bg: C.grey, fs: 16 }),
    T(470, 92, 'W1: meeting 14:00', { fs: 14, color: C.sGrey, s: 1 }),
    A(162, 126, 456, 52, 'refresh 1', { s: 2 }),
    T(10, 40, 'read-set = { W1 }', { s: 2, fs: 16, color: C.sViolet }),
    A(162, 168, 456, 240, 'refresh 2', { s: 3, stroke: C.sRed }),
    T(10, 200, 'meeting vanished ✗', { s: 3, fs: 16, color: C.sRed }),
    T(10, 240, 'MR: B rejected, read A ✓', { s: 4, fs: 16, color: C.sGreen }),
  ],
};

DIAGRAMS.staging = {
  w: 760, h: 390,
  steps: [
    'Before the trip, the data pump on the Oslo desktop predicts which files will be needed and prefetches them from the file server.',
    'It pushes them encrypted to a surrogate (staging server) near the destination; the surrogate is not trusted.',
    'The keys and hashes go to the mobile client over a secure channel, so only it can decrypt and verify the files.',
    'In the hotel, staged files are read from the surrogate over one fast hop.',
    'A file that was not staged, and every modification, still go to the far file server: high latency.',
  ],
  els: [
    T(20, 4, 'Oslo', { fs: 18, color: C.sGrey }), T(470, 4, 'Hotel in Australia', { fs: 18, color: C.sGrey }),
    L(420, 10, 420, 350, { stroke: C.sGrey, dashed: true, sw: 1 }),
    R('fs', 20, 40, 170, 60, 'File server', { bg: C.blue }),
    R('dp', 20, 220, 200, 70, 'Desktop\n(file client + data pump)', { bg: C.yellow, fs: 15 }),
    R('sur', 520, 40, 200, 64, 'Surrogate\n(staging server)', { bg: C.green, fs: 16 }),
    R('cl', 520, 230, 200, 64, 'Mobile client\n(+ client proxy)', { bg: C.yellow, fs: 16 }),
    A(100, 104, 100, 216, 'prefetch', { s: 1 }),
    A(224, 230, 516, 80, 'encrypted files', { s: 2, stroke: C.sViolet }),
    A(224, 275, 516, 270, 'keys + hashes (secure channel)', { s: 3, stroke: C.sViolet, dashed: true }),
    A(620, 108, 620, 226, 'staged reads: fast', { s: 4, stroke: C.sGreen, sw: 4 }),
    P([[560, 298], [560, 350], [6, 350], [6, 70], [16, 70]], { s: 5, stroke: C.sOrange, dashed: true }),
    T(150, 356, 'unstaged reads + modifications: high latency', { s: 5, fs: 14, color: C.sOrange }),
  ],
};

DIAGRAMS.offload = {
  w: 700, h: 230,
  steps: [
    'A thin mobile client has a heavy task (speech recognition, image processing) but little CPU and battery.',
    'It ships the input to a nearby surrogate: a more powerful machine reachable over one fast wireless hop.',
    'The surrogate does the heavy computation.',
    'Only the result returns, so the phone saves time and energy.',
  ],
  els: [
    R('ph', 10, 70, 160, 80, 'Mobile device\n(thin client)', { bg: C.yellow, fs: 16 }),
    R('su', 470, 60, 210, 100, 'Surrogate\n(nearby server)', { bg: C.green, fs: 17 }),
    T(10, 160, 'heavy task:\nspeech → text', { fs: 14, color: C.sGrey, s: 1 }),
    A(174, 92, 466, 92, 'input (audio)', { s: 2, stroke: C.sOrange }),
    T(500, 170, '⚙ computing…', { fs: 16, color: C.sGreen, s: 3 }),
    A(466, 130, 174, 130, 'result (text)', { s: 4, stroke: C.sGreen }),
  ],
};

// ================= Load balancing =================
DIAGRAMS.ecmpCollision = {
  w: 700, h: 300,
  steps: [
    'Two long-lived "elephant" flows F1 and F2 reach switch S, which has two equal-cost paths to D.',
    'ECMP picks a path with a static hash of the header fields. Both flows happen to hash onto path A.',
    'Path A is congested while path B sits idle: ECMP ignores flow size and current load.',
  ],
  els: [
    R('s', 150, 115, 90, 56, 'S', { bg: C.blue }),
    R('a', 320, 30, 90, 56, 'A', { bg: C.grey }),
    R('b', 320, 200, 90, 56, 'B', { bg: C.grey }),
    R('d', 490, 115, 90, 56, 'D', { bg: C.blue }),
    L(240, 130, 320, 70), L(410, 70, 490, 130), L(240, 160, 320, 220), L(410, 220, 490, 160),
    A(10, 120, 146, 132, 'F1', { s: 1, stroke: C.sOrange, sw: 4 }),
    A(10, 168, 146, 156, 'F2', { s: 1, stroke: C.sOrange, sw: 4 }),
    T(10, 20, 'hash(F1) = hash(F2) → path A', { s: 2, fs: 15, color: C.sViolet }),
    L(242, 126, 318, 66, { s: 2, stroke: C.sRed, sw: 5 }), A(412, 66, 488, 126, null, { s: 2, stroke: C.sRed, sw: 5 }),
    T(430, 30, 'congested ✗', { s: 3, color: C.sRed, fs: 16 }),
    T(430, 240, 'idle capacity', { s: 3, color: C.sGreen, fs: 16 }),
    R('bh', 314, 194, 102, 68, null, { stroke: C.sGreen, sw: 3, dashed: true, s: 3 }),
  ],
};

(() => {
  // k = 4 fat-tree
  const els = [];
  const coreX = (j) => 110 + j * 170;
  for (let j = 0; j < 4; j++) els.push(R('c' + j, coreX(j), 10, 70, 32, 'C' + j, { bg: C.blue, fs: 14, sharp: true }));
  for (let p = 0; p < 4; p++) {
    const x0 = 14 + p * 196;
    els.push(R('pod' + p, x0 - 6, 100, 186, 230, null, { dashed: true, stroke: C.sGrey, sw: 1 }));
    els.push(T(x0 + 54, 304, 'pod ' + p, { fs: 15, color: C.sGrey }));
    for (let a = 0; a < 2; a++) {
      const ax = x0 + 8 + a * 96;
      els.push(R('a' + p + a, ax, 112, 70, 30, 'agg', { bg: C.green, fs: 13, sharp: true }));
      els.push(R('e' + p + a, ax, 190, 70, 30, 'edge', { bg: C.yellow, fs: 13, sharp: true }));
      for (const j of [2 * a, 2 * a + 1]) els.push(L(ax + 35, 112, coreX(j) + 35, 42, { sw: 1, stroke: C.sBlue }));
      for (let e = 0; e < 2; e++) els.push(L(ax + 35, 142, x0 + 8 + e * 96 + 35, 190, { sw: 1 }));
      for (let h = 0; h < 2; h++) {
        const hx = ax + 2 + h * 36;
        els.push(R('h' + p + a + h, hx, 252, 30, 30, null, { shape: 'ellipse', bg: C.grey }));
        els.push(L(ax + 35, 220, hx + 15, 252, { sw: 1 }));
      }
    }
  }
  els.push(T(10, 340, 'k = 4: 4 pods · (k/2)² = 4 core · 2 agg + 2 edge per pod · k³/4 = 16 hosts · every switch has 4 ports', { fs: 13, color: C.sGrey }));
  DIAGRAMS.fatTree = { w: 800, h: 362, els };
})();

(() => {
  const els = [];
  const lay = [['core', 2, C.blue, 20], ['agg', 4, C.green, 110], ['edge', 4, C.yellow, 200]];
  const X = (n, i) => 150 + (i + 0.5) * (560 / n) - 45;
  lay.forEach(([n, cnt, bg, y]) => { for (let i = 0; i < cnt; i++) els.push(R(n + i, X(cnt, i), y, 90, 34, n, { bg, fs: 14, sharp: true })); });
  for (let a = 0; a < 4; a++) for (let c = 0; c < 2; c++) els.push(L(X(4, a) + 45, 110, X(2, c) + 45, 54, { sw: 3, stroke: C.sBlue }));
  for (let e = 0; e < 4; e++) for (const a of e < 2 ? [0, 1] : [2, 3]) els.push(L(X(4, e) + 45, 200, X(4, a) + 45, 144, { sw: 3, stroke: C.sBlue }));
  for (let e = 0; e < 4; e++) {
    els.push(R('hs' + e, X(4, e) - 10, 280, 110, 34, 'hosts ' + (e * 20) + '–' + (e * 20 + 19), { bg: C.grey, fs: 13 }));
    els.push(L(X(4, e) + 45, 234, X(4, e) + 45, 280, { sw: 1 }));
  }
  els.push(T(10, 26, 'Core layer', { fs: 15 }), T(10, 116, 'Aggregation', { fs: 15 }), T(10, 206, 'Edge (ToR)', { fs: 15 }), T(10, 286, 'Servers', { fs: 15 }));
  els.push(T(150, 330, 'thick blue = 10 GbE switch links · thin = 1 GbE to servers', { fs: 14, color: C.sGrey }));
  DIAGRAMS.vl2 = { w: 720, h: 356, els };
})();

(() => {
  const els = [];
  const sx = (g, i) => 20 + g * 180 + i * 40;
  for (let g = 0; g < 4; g++) {
    els.push(R('l0' + g, sx(g, 0) + 20, 160, 100, 32, '<0,' + g + '>', { bg: C.green, fs: 14, sharp: true }));
    for (let i = 0; i < 4; i++) {
      els.push(R('s' + g + i, sx(g, i), 240, 34, 34, null, { shape: 'ellipse', bg: C.yellow }));
      els.push(T(sx(g, i) + 8, 278, '' + g + i, { fs: 13 }));
      els.push(L(sx(g, i) + 17, 240, sx(g, 0) + 70, 192, { sw: 1 }));
    }
  }
  for (let i = 0; i < 4; i++) {
    const x = 60 + i * 180;
    els.push(R('l1' + i, x, 20, 100, 32, '<1,' + i + '>', { bg: C.blue, fs: 14, sharp: true }));
    for (let g = 0; g < 4; g++) els.push(L(x + 50, 52, sx(g, i) + 17, 240, { sw: 1, stroke: C.sBlue }));
  }
  els.push(T(20, 304, 'BCube1, n = 4: server "gi" connects to level-0 switch <0,g> and level-1 switch <1,i>', { fs: 13, color: C.sGrey }));
  DIAGRAMS.bcube = { w: 740, h: 330, els };
})();

(() => {
  const els = [];
  const N = 5, cx = 330, cy = 250, R0 = 185;
  const center = (i) => [cx + R0 * Math.sin((2 * Math.PI * i) / N), cy - R0 * Math.cos((2 * Math.PI * i) / N)];
  // server k of cell i links to cell (k < i ? k : k + 1); place it facing that cell
  const serverPos = (i, k) => {
    const j = k < i ? k : k + 1;
    const [x1, y1] = center(i), [x2, y2] = center(j);
    const d = Math.hypot(x2 - x1, y2 - y1);
    return [x1 + ((x2 - x1) / d) * 50, y1 + ((y2 - y1) / d) * 50, j];
  };
  for (let i = 0; i < N; i++) {
    const [x, y] = center(i);
    els.push(T(x - 34, y + 64, 'DCell0[' + i + ']', { fs: 13, color: C.sGrey }));
    els.push(R('cell' + i, x - 70, y - 70, 140, 140, null, { shape: 'ellipse', dashed: true, stroke: C.sGrey, sw: 1 }));
    els.push(R('sw' + i, x - 18, y - 12, 36, 24, null, { bg: C.green, sharp: true }));
    for (let k = 0; k < 4; k++) {
      const [px, py] = serverPos(i, k);
      els.push(L(x, y, px, py, { sw: 1, stroke: C.sGrey }));
      els.push(R('sv' + i + k, px - 11, py - 11, 22, 22, null, { shape: 'ellipse', bg: C.yellow }));
    }
  }
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
    const [ax, ay] = serverPos(i, j - 1), [bx, by] = serverPos(j, i);
    els.push(L(ax, ay, bx, by, { sw: 2, stroke: C.sBlue }));
  }
  els.push(T(10, 6, 'DCell1, n = 4: 5 DCell0s, each = 1 mini-switch + 4 servers.\nEvery pair of cells is joined by exactly one server–server link.', { fs: 13, color: C.sGrey }));
  DIAGRAMS.dcell = { w: 660, h: 490, els };
})();

DIAGRAMS.lbProcedures = {
  w: 760, h: 270,
  steps: [
    'Procedure 1: collect congestion information, e.g. TCP signals, sending rates or switch queue lengths.',
    'Procedure 2: select paths using that information (least congested, less congested, or simply round-robin).',
    'Flows are placed on the chosen paths in the network.',
    'The network\'s new state feeds back into the next round of measurement.',
  ],
  els: [
    R('p1', 10, 60, 210, 90, '1. Collect\ncongestion info', { bg: C.yellow, s: 1 }),
    T(10, 160, 'TCP signals, sending rate,\nswitch queue length', { fs: 13, color: C.sGrey, s: 1 }),
    R('p2', 280, 60, 210, 90, '2. Select\npaths', { bg: C.green, s: 2 }),
    T(280, 160, 'least / less congested,\nround-robin', { fs: 13, color: C.sGrey, s: 2 }),
    A(222, 105, 276, 105, null, { s: 2 }),
    R('net', 550, 55, 200, 100, 'Network\n(flows on paths)', { bg: C.blue, shape: 'ellipse', s: 3 }),
    A(492, 105, 546, 105, null, { s: 3 }),
    P([[650, 158], [650, 245], [240, 245], [240, 140], [224, 140]], { s: 4, stroke: C.sViolet, dashed: true }),
    T(420, 222, 'feedback', { fs: 14, color: C.sViolet, s: 4 }),
  ],
};

(() => {
  const els = [];
  els.push(R('cen', 170, 50, 140, 40, 'Centralized', { bg: C.blue, sharp: true }));
  els.push(R('dis', 560, 50, 140, 40, 'Distributed', { bg: C.green, sharp: true }));
  L(240, 30, 630, 30);
  els.push(L(240, 20, 630, 20), L(240, 20, 240, 50), L(630, 20, 630, 50));
  const leaves = [
    ['Energy\nAware', 'DENS, MESF,\ne-STAB, HEROS', 70, 240],
    ['Energy\nAgnostic', 'Hedera, Mahout,\nMicroTE, Freeway,\nFastpass, FDALB', 250, 240],
    ['Global\nCongestion Aware', 'MPTCP, PEFT,\nFlowBender, CONGA,\nExpeditus, HULA,\nCLOVE, DiFS', 470, 630],
    ['Local\nCongestion Aware', 'DeTail, DRB,\nLocalFlow, RPS,\nRepFlow, TinyFlow,\nPresto, DRILL', 670, 630],
  ];
  leaves.forEach(([t, ex, x, px], i) => {
    els.push(R('lf' + i, x - 80, 140, 160, 54, t, { bg: i < 2 ? C.blue : C.green, fs: 15, sharp: true }));
    els.push(L(x, 140, x, 116), L(x, 116, px, 116));
    els.push(T(x - 78, 204, ex, { fs: 13 }));
  });
  els.push(L(240, 90, 240, 116), L(630, 90, 630, 116));
  DIAGRAMS.lbTaxonomy = { w: 780, h: 290, els };
})();

// ================= Simulators =================
DIAGRAMS.ifogsimLayers = {
  w: 600, h: 356,
  els: [
    ...STACK('if', 10, 346, 440, 42, [
      'IoT sensors and actuators', 'Fog devices', 'Data streams', 'Infrastructure monitoring',
      'Resource management', 'Application models', 'IoT applications'],
      { bgs: [C.yellow, C.yellow, C.grey, C.green, C.green, C.blue, C.blue], fs: 15 }),
    T(462, 166, '← monitoring', { fs: 14, color: C.sGreen }),
    T(462, 118, '← placement,\n   scheduling', { fs: 14, color: C.sGreen }),
    R('pw', 462, 236, 130, 64, 'Power\nmonitoring', { bg: C.green, fs: 14, dashed: true }),
  ],
};

DIAGRAMS.cloudsimsdnLayers = {
  w: 560, h: 380,
  els: [
    ...STACK('cs', 10, 370, 400, 42, ['CloudSim core', 'Cloud resources', 'Resource allocation', 'Resource provisioning', 'VM services', 'Virtual topology', 'Workload'],
      { bgs: [C.grey, C.blue, C.green, C.green, C.green, C.green, C.yellow] }),
    L(418, 86, 418, 268, { stroke: C.sGreen }),
    T(428, 160, 'the four\nmiddle layers', { fs: 14, color: C.sGreen }),
  ],
};

DIAGRAMS.yafs = {
  w: 640, h: 330,
  els: [
    R('app', 110, 10, 420, 40, 'Application', { bg: C.blue, sharp: true }),
    R('rm', 110, 62, 420, 96, null, { stroke: C.sGrey, dashed: true, sw: 1 }),
    T(120, 66, 'resource management', { fs: 13, color: C.sGrey }),
    R('sel', 120, 92, 125, 50, 'Selection', { bg: C.green, sharp: true, fs: 16 }),
    R('pop', 258, 92, 125, 50, 'Population', { bg: C.green, sharp: true, fs: 16 }),
    R('pla', 396, 92, 125, 50, 'Placement', { bg: C.green, sharp: true, fs: 16 }),
    R('top', 110, 170, 420, 40, 'Topology', { bg: C.yellow, sharp: true }),
    R('core', 110, 222, 420, 40, 'Core (DES events)', { bg: C.violet, sharp: true }),
    R('res', 110, 274, 420, 40, 'raw + graphic results', { bg: C.grey, sharp: true, fs: 15 }),
    R('ut', 10, 10, 86, 304, 'utility\npkgs', { bg: C.grey, sharp: true, fs: 13 }),
    R('st', 544, 10, 86, 304, 'stats', { bg: C.grey, sharp: true, fs: 13 }),
  ],
};

DIAGRAMS.emufog = {
  w: 640, h: 330,
  els: [
    R('in', 10, 10, 480, 70, 'Input domain\nreader · topology · settings', { bg: C.yellow, fs: 16 }),
    R('pl', 10, 120, 480, 70, 'Placement domain\nplacement · node config · Docker apps', { bg: C.green, fs: 16 }),
    R('ex', 10, 230, 480, 70, 'Export domain\ntopology + container exporter', { bg: C.blue, fs: 16 }),
    A(250, 82, 250, 116), A(250, 192, 250, 226),
    A(494, 265, 600, 265, null), T(510, 280, 'MaxiNet\n(emulation)', { fs: 14 }),
  ],
};

// ================= Containers =================
DIAGRAMS.containerVsVm = {
  w: 720, h: 340,
  els: [
    T(20, 4, 'Containers', { fs: 18 }), T(390, 4, 'Virtual machines', { fs: 18 }),
    R('ci', 10, 270, 320, 40, 'Infrastructure', { bg: C.grey, sharp: true }),
    R('co', 10, 222, 320, 40, 'Host operating system', { bg: C.blue, sharp: true }),
    R('cd', 10, 174, 320, 40, 'Docker engine', { bg: C.violet, sharp: true }),
    ...['A', 'B', 'C', 'D', 'E', 'F'].map((t, i) => R('ca' + i, 10 + i * 54, 110, 50, 58, 'App\n' + t, { bg: C.yellow, sharp: true, fs: 13 })),
    T(10, 40, 'share the host kernel\nMBs · start in seconds', { fs: 14, color: C.sGreen }),
    R('vi', 380, 270, 330, 40, 'Infrastructure', { bg: C.grey, sharp: true }),
    R('vh', 380, 222, 330, 40, 'Hypervisor', { bg: C.violet, sharp: true }),
    ...[0, 1, 2].flatMap((i) => [
      R('vg' + i, 380 + i * 112, 150, 106, 66, 'Guest OS', { bg: C.blue, sharp: true, fs: 14 }),
      R('va' + i, 380 + i * 112, 94, 106, 50, 'App ' + 'ABC'[i], { bg: C.yellow, sharp: true, fs: 14 }),
    ]),
    T(380, 40, 'full OS per VM\nGBs · boot in minutes', { fs: 14, color: C.sOrange }),
  ],
};

DIAGRAMS.dockerFlow = {
  w: 800, h: 320,
  steps: [
    'docker pull: the client asks the daemon, which downloads the image from a registry (e.g. Docker Hub).',
    'docker run: the daemon creates a container from the image. The image is the template; the container is the running instance.',
    'docker build: the daemon builds a new image from a Dockerfile; docker push can upload it to the registry.',
  ],
  els: [
    R('cli', 10, 80, 150, 140, 'Client\n\ndocker build\ndocker pull\ndocker run', { bg: C.yellow, fs: 15 }),
    R('host', 280, 20, 300, 280, null, { stroke: C.sGrey, dashed: true }),
    T(292, 28, 'Docker host', { fs: 15, color: C.sGrey }),
    R('dae', 310, 60, 240, 50, 'Docker daemon', { bg: C.violet }),
    R('ctr', 310, 170, 110, 100, 'Containers', { bg: C.green, fs: 16 }),
    R('img', 440, 170, 110, 100, 'Images', { bg: C.blue }),
    R('reg', 640, 170, 150, 100, 'Registry', { bg: C.orange }),
    A(162, 100, 306, 78, 'pull', { s: 1 }),
    A(636, 220, 554, 220, 'image', { s: 1, stroke: C.sOrange }),
    A(162, 150, 306, 92, 'run', { s: 2 }),
    A(436, 220, 424, 220, null, { s: 2, stroke: C.sGreen, sw: 3 }),
    T(330, 280, 'image → container', { s: 2, fs: 13, color: C.sGreen }),
    A(162, 200, 306, 104, 'build', { s: 3 }),
    A(495, 114, 495, 166, null, { s: 3, stroke: C.sBlue }),
  ],
};

// ================= Healthcare =================
DIAGRAMS.hcOffload = {
  w: 760, h: 230,
  steps: [
    'A wearable sensor samples continuously but has a tiny battery and CPU.',
    'It offloads the raw data over a short link to a fog gateway (phone or home router).',
    'The gateway filters, analyses and computes, e.g. detects an abnormal heart rhythm.',
    'Only results or alerts go on to the cloud. The sensor\'s battery lasts much longer.',
  ],
  els: [
    R('se', 10, 80, 150, 70, 'Wearable\nsensor', { bg: C.yellow, s: 0 }),
    T(10, 160, 'small battery', { fs: 14, color: C.sGrey, s: 1 }),
    R('gw', 290, 70, 180, 90, 'Fog gateway\n(phone / router)', { bg: C.green, fs: 16 }),
    R('cl', 600, 70, 150, 90, 'Cloud', { bg: C.blue, shape: 'ellipse' }),
    A(162, 115, 286, 115, 'raw data', { s: 2, stroke: C.sOrange, sw: 3 }),
    T(300, 170, 'filter · analyse · detect', { fs: 14, color: C.sGreen, s: 3 }),
    A(472, 115, 596, 115, 'results only', { s: 4, stroke: C.sBlue, sw: 1 }),
  ],
};

DIAGRAMS.latencyPaths = {
  w: 760, h: 270,
  steps: [
    'Device-only: no network at all, so the lowest delay, but the tiny device lacks CPU and energy for heavy processing.',
    'Fog: one short hop to a nearby gateway and back. Near-device latency, with much more compute.',
    'Device-to-cloud: a long trip over the WAN plus processing time in a busy data centre. Highest latency.',
  ],
  els: [
    T(10, 20, 'Device-only', { fs: 16 }), T(10, 110, 'Fog', { fs: 16 }), T(10, 200, 'Device-to-cloud', { fs: 16 }),
    R('d1', 150, 10, 90, 44, 'sensor', { bg: C.yellow, fs: 15 }),
    T(260, 22, '↻ compute locally (little CPU)', { fs: 14, color: C.sGrey, s: 1 }),
    R('d2', 150, 100, 90, 44, 'sensor', { bg: C.yellow, fs: 15 }),
    R('g2', 320, 100, 110, 44, 'gateway', { bg: C.green, fs: 15 }),
    A(242, 114, 316, 114, null, { s: 2, stroke: C.sGreen }), A(316, 132, 242, 132, null, { s: 2, stroke: C.sGreen }),
    T(450, 110, 'short hop', { fs: 14, color: C.sGreen, s: 2 }),
    R('d3', 150, 184, 90, 64, 'sensor', { bg: C.yellow, fs: 15 }),
    R('c3', 620, 184, 130, 64, 'data centre', { bg: C.blue, fs: 15 }),
    A(242, 194, 616, 194, 'WAN: long distance', { s: 3, stroke: C.sOrange }),
    A(616, 238, 242, 238, '+ DC response time', { s: 3, stroke: C.sOrange }),
  ],
};

(() => {
  // Redrawn from the question sheet (8-healthcare, p.3): devices placed in the band where the figure shows them.
  const els = [];
  const CW = 190, X0 = 110;
  const layers = [['Cloud', 10, 56], ['WAN', 70, 62], ['LAN', 136, 82], ['PAN / BAN', 222, 86]];
  layers.forEach(([t, y, h], i) => {
    els.push(R('lay' + i, X0 - 6, y, CW * 5 + 6, h, null, { bg: i % 2 ? C.grey : 'transparent', stroke: 'transparent', sharp: true }));
    els.push(T(10, y + h / 2 - 10, t, { fs: 15 }));
  });
  const B = (id, col, dx, y, w, text, bg) => R(id, X0 + col * CW + dx, y, w, 34, text, { bg: bg || C.yellow, fs: 11 });
  const cols = ['Mobile', 'Home', 'Hospital', 'Non-hospital', 'Transport'];
  cols.forEach((name, i) => {
    const x = X0 + i * CW;
    els.push(R('cl' + i, x + 50, 16, 84, 40, 'cloud', { shape: 'ellipse', bg: C.blue, fs: 13 }));
    els.push(L(x + 92, 58, x + 92, 300, { stroke: C.sGrey, dashed: true, sw: 1 }));
    els.push(T(x + 50, 318, name, { fs: 16 }));
  });
  els.push(
    // Mobile: phone is the hub between body sensors and the cloud
    B('m1', 0, 60, 182, 64, 'phone'),
    B('m2', 0, 4, 232, 86, 'personal\nmonitoring eq.'),
    B('m3', 0, 96, 268, 80, 'smartwatch'),
    // Home
    B('h1', 1, 40, 112, 104, 'private WiFi router'),
    B('h2', 1, 30, 162, 124, 'monitoring eq. at home'),
    B('h3', 1, 56, 250, 72, 'body sensor'),
    // Hospital
    B('p0', 2, 100, 76, 82, 'WAN GW'),
    B('p1', 2, 46, 112, 92, 'WiFi router'),
    B('p2', 2, 2, 146, 86, 'local data\ncentre'),
    B('p3', 2, 104, 150, 80, 'medical eq.'),
    B('p4', 2, 40, 196, 140, 'proprietary access point'),
    B('p5', 2, 2, 236, 86, 'patient\nmonitoring eq.'),
    B('p6', 2, 98, 262, 90, 'proprietary\nBAN/PAN GW'),
    // Non-hospital (clinics, doctor's offices, nursing homes)
    B('n1', 3, 46, 112, 92, 'WiFi router'),
    B('n2', 3, 6, 150, 82, 'local server'),
    B('n3', 3, 104, 150, 78, 'devices'),
    B('n4', 3, 60, 190, 64, 'phone'),
    B('n5', 3, 56, 256, 72, 'body sensor'),
    // Transport (ambulance)
    B('t1', 4, 20, 112, 144, 'WiFi-to-cellular router'),
    B('t2', 4, 20, 160, 144, 'medical / monitoring\neq. in transport'),
    B('t3', 4, 56, 256, 72, 'sensors'),
  );
  els.push(T(X0, 344, 'Redrawn from the figure on the question sheet. Lines = the path from the patient up to the cloud.', { fs: 13, color: C.sGrey }));
  DIAGRAMS.hcScenarios = { w: X0 + CW * 5 + 10, h: 370, els };
})();

// ================= Group project =================
DIAGRAMS.streetRoute = {
  w: 780, h: 420,
  steps: [
    'The truck enters on the top street, driving right to left.',
    'It stops next to the first can and asks "1-Is the can full?" until it gets an answer (3 losses, answered on the 4th try).',
    'It turns down the vertical street to the bottom street.',
    'It stops at anotherCan and asks "4-Is the can full?" the same way.',
    'It drives off to the right along the bottom street. The run ends at about 17.9 s.',
  ],
  els: [
    // streets from layout.xml, scaled 0.85
    P([[574, 78], [55, 78], [55, 373], [574, 373]], { none: true, sw: 3, stroke: C.sGrey }),
    P([[574, 161], [134, 161], [134, 293], [574, 293]], { none: true, sw: 3, stroke: C.sGrey }),
    R('can', 140, 30, 90, 40, 'can', { bg: C.yellow, fs: 15 }),
    R('can2', 182, 236, 110, 40, 'anotherCan', { bg: C.yellow, fs: 14 }),
    R('cloud', 610, 170, 150, 70, 'cloud', { bg: C.blue, shape: 'ellipse' }),
    P([[531, 122], [108, 122]], { s: 1, stroke: C.sOrange, sw: 3 }),
    T(60, 92, '① asks can', { s: 2, fs: 14, color: C.sGreen }),
    A(130, 120, 180, 72, null, { s: 2, stroke: C.sGreen, dashed: true }),
    P([[108, 122], [108, 321]], { s: 3, stroke: C.sOrange, sw: 3 }),
    P([[108, 321], [162, 321]], { s: 4, stroke: C.sOrange, sw: 3 }),
    A(170, 318, 220, 280, null, { s: 4, stroke: C.sGreen, dashed: true }),
    T(160, 334, '② asks anotherCan', { s: 4, fs: 14, color: C.sGreen }),
    P([[162, 321], [534, 321]], { s: 5, stroke: C.sOrange, sw: 3 }),
    T(400, 96, 'truck route', { fs: 14, color: C.sOrange, s: 1 }),
  ],
};

const LANES = [['ph', 80, 'smartphone', C.yellow], ['c1', 300, 'can', C.green], ['c2', 510, 'anotherCan', C.green], ['cl', 720, 'cloud', C.blue]];
DIAGRAMS.seqCloud = {
  w: 800, h: 420,
  steps: [
    '"1-Is the can full?" is lost three times; the phone resends after each timeout.',
    'The 4th attempt reaches the can.',
    'The can answers 3-YES over WiFi.',
    'The phone sends 7-Collect garbage to the cloud over the slow link.',
    'The cloud confirms with 8-OK (slow).',
    'At the second can, "4-Is the can full?" is also lost three times.',
    'The 4th attempt arrives.',
    'anotherCan answers 6-YES.',
    'The phone sends 9-Collect garbage (slow).',
    'The cloud confirms with 10-OK (slow).',
  ],
  els: SEQ(LANES, [
    ['ph', 'c1', '1-Is the can full?', 'lost'], ['ph', 'c1', '1-Is the can full?'], ['c1', 'ph', '3-YES'],
    ['ph', 'cl', '7-Collect garbage', 'slow'], ['cl', 'ph', '8-OK', 'slow'],
    ['ph', 'c2', '4-Is the can full?', 'lost'], ['ph', 'c2', '4-Is the can full?'], ['c2', 'ph', '6-YES'],
    ['ph', 'cl', '9-Collect garbage', 'slow'], ['cl', 'ph', '10-OK', 'slow'],
  ]),
};
DIAGRAMS.seqFog = {
  w: 800, h: 420,
  steps: [
    '"1-Is the can full?" is lost three times.',
    'The 4th attempt reaches the can.',
    'The can answers 3-YES to the phone…',
    '…and itself sends 7-Collect garbage to the cloud over its fast link.',
    'The cloud confirms with 8-OK to the can (fast).',
    '"4-Is the can full?" is lost three times.',
    'The 4th attempt arrives.',
    'anotherCan answers 6-YES…',
    '…and sends 9-Collect garbage itself (fast).',
    'The cloud confirms with 10-OK (fast). The phone never talks to the cloud.',
  ],
  els: SEQ(LANES, [
    ['ph', 'c1', '1-Is the can full?', 'lost'], ['ph', 'c1', '1-Is the can full?'], ['c1', 'ph', '3-YES'],
    ['c1', 'cl', '7-Collect garbage', 'fast'], ['cl', 'c1', '8-OK', 'fast'],
    ['ph', 'c2', '4-Is the can full?', 'lost'], ['ph', 'c2', '4-Is the can full?'], ['c2', 'ph', '6-YES'],
    ['c2', 'cl', '9-Collect garbage', 'fast'], ['cl', 'c2', '10-OK', 'fast'],
  ]),
};
DIAGRAMS.seqNoGarbage = {
  w: 800, h: 260,
  steps: [
    '"1-Is the can full?" is lost three times.',
    'The 4th attempt reaches the can.',
    'The can is empty: 2-NO.',
    '"4-Is the can full?" is lost three times.',
    'The 4th attempt arrives.',
    'anotherCan is empty too: 5-NO. Messages 3, 6 and 7–10 never exist; the cloud stays silent.',
  ],
  els: SEQ(LANES, [
    ['ph', 'c1', '1-Is the can full?', 'lost'], ['ph', 'c1', '1-Is the can full?'], ['c1', 'ph', '2-NO'],
    ['ph', 'c2', '4-Is the can full?', 'lost'], ['ph', 'c2', '4-Is the can full?'], ['c2', 'ph', '5-NO'],
  ]),
};

DIAGRAMS.timeoutRetry = {
  w: 620, h: 340,
  steps: [
    'The phone sends "1-Is the can full?" and starts a 1 s timeout (a self-message).',
    'The can drops it (lost #1). The timer fires, so the phone resends.',
    'Lost #2 and #3 go the same way.',
    'The 4th copy is accepted.',
    'The can answers 3-YES; the phone cancels the pending timer (cancelEvent) and drives on.',
  ],
  els: [
    R('hp', 40, 10, 130, 40, 'smartphone', { bg: C.yellow, fs: 16 }),
    R('hc', 420, 10, 130, 40, 'can', { bg: C.green, fs: 16 }),
    L(105, 50, 105, 320, { stroke: C.sGrey, dashed: true, sw: 1 }), L(485, 50, 485, 320, { stroke: C.sGrey, dashed: true, sw: 1 }),
    A(105, 80, 480, 100, 'try 1', { s: 1, stroke: C.sRed, dashed: true, head: 'bar', fs: 13 }),
    R('to1', 20, 84, 70, 44, '1 s', { s: 1, fs: 13, bg: C.violet }),
    T(500, 92, '✗ lost', { s: 2, color: C.sRed, fs: 15 }),
    A(105, 140, 480, 160, 'try 2', { s: 3, stroke: C.sRed, dashed: true, head: 'bar', fs: 13 }),
    A(105, 190, 480, 210, 'try 3', { s: 3, stroke: C.sRed, dashed: true, head: 'bar', fs: 13 }),
    T(500, 150, '✗ lost\n\n\n✗ lost', { s: 3, color: C.sRed, fs: 15 }),
    A(105, 240, 480, 260, 'try 4', { s: 4 }),
    A(480, 285, 108, 305, '3-YES', { s: 5, stroke: C.sGreen }),
    T(120, 314, 'cancel timer', { s: 5, fs: 13, color: C.sViolet }),
  ],
};

DIAGRAMS.latencyRace = {
  w: 760, h: 230,
  steps: [
    'Cloud solution: 7-Collect garbage goes phone → cloud over the slow link (100 ms + 512 bit / 10 Mbps), and 8-OK comes back: ≈ 200.1 ms per can.',
    'Fog solution: the can sends 7 over the fast link (5 ms + 512 bit / 100 Mbps) and gets 8-OK back: ≈ 10.01 ms per can, about 20× faster.',
  ],
  els: [
    T(10, 20, 'Cloud (slow)', { fs: 16 }), T(10, 110, 'Fog (fast)', { fs: 16 }),
    R('bc', 140, 10, 500, 46, '≈ 200.1 ms per can (400.2 ms total)', { bg: C.orange, sharp: true, fs: 15, s: 1 }),
    R('bf', 140, 100, 26, 46, null, { bg: C.green, sharp: true, s: 2 }),
    T(180, 112, '≈ 10.01 ms per can', { fs: 15, s: 2, color: C.sGreen }),
    L(140, 170, 640, 170, { stroke: C.sGrey, sw: 1 }),
    T(130, 180, '0', { fs: 13, color: C.sGrey }), T(370, 180, '100 ms', { fs: 13, color: C.sGrey }), T(620, 180, '200 ms', { fs: 13, color: C.sGrey }),
    T(140, 202, 'Collect garbage → OK, measured in our run', { fs: 13, color: C.sGrey }),
  ],
};
