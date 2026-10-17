import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
const KIT = "/root/.claude/skills/anatomy";
const k = await import(`${KIT}/kit/iso-kit.mjs`);
const G = await import(`${KIT}/kit/lathe.mjs`);
const { tubePieces, tubeSvg } = await import(`${KIT}/kit/tube.mjs`);
const A = await import(`${KIT}/kit/audit.mjs`);
const { glCamera } = await import(`${KIT}/kit/gl.mjs`);
const { kitScript, glScript } = await import(`${KIT}/scripts/inline-kit.mjs`);
import { outlet, tempOf, PRESSURE, T_MIN, T_MAX } from "./model.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const THEME = process.argv.includes("--dark") ? "dark" : "light";
const DEG = Math.PI / 180;

const W = 760;
const H = 640;
const AZIMUTH = 45;
const ELEVATION = 31;

// World: x along the furnace, y across it (+y is the open, cut-away side), z up. One unit is about 4 cm.
const PLATE = { x: -158, y: -84, w: 400, d: 164, r: 9 };
const PLATE_H = 10;
const FOOT_H = 6;
const BOX = { x: -115, y: -42, w: 230, d: 84 };
const WALL = 8;
const Z_FLOOR = 92;
const Z_IN = Z_FLOOR + WALL;
const Z_ROOF = 224;
const Z_TOP = Z_ROOF + WALL;
const TUBES = [-90, -60, -30, 0, 30, 60, 90];
const CUT = 0;
const TUBE_R = 5.6;
const TUBE_BOTTOM = 78;
const TUBE_TOP = 242;
const CAP_TOP = TUBE_TOP + 6;
// Burner lanes sit either side of the tube row, the two burners of a pair facing each other across it. Seen from here the near lane's flames fall between tubes and the far lane's behind them.
const BURNER_X = [0, 1].map(() => TUBES.slice(0, 6).map((x) => x + 7));
const ROWS = [-22, 22];
const FUEL_Z = 258;
const FUEL_R = 2.2;
const FEED_Z = 274;
const FEED_R = 4;
const COLL_Z = 40;
const COLL_R = 5;
const COLUMNS = [-100, -45, 45, 100];
const RISER_X = 150;
const DRUM = { x0: 172, x1: 220, r: 15, z: 40 };
const STEAM_Z = 84;
const ANALYZER = { x: 150, y: 40, w: 46, d: 16, r: 1.5 };
const ANALYZER_H = 40;

const P = k.fitProjection(
  [...k.boxCorners(PLATE, -PLATE_H - FOOT_H, 0), [BOX.x, BOX.y, FEED_Z + 6], [RISER_X + 10, 0, FEED_Z + 6], [BOX.x, BOX.y + BOX.d, FEED_Z]],
  W,
  H,
  { pad: 30, azimuth: AZIMUTH, elevation: ELEVATION },
);
const V = G.viewOf(P);
const KS = G.scaleOf(P);
const at = (point) => k.iso(point, P);
const S = (paths, style) => k.solidSvg(paths, style);
const Ln = (d, style) => k.lineSvg(d, style);
const Dots = (points, style) => k.dotsSvg(points, style);
const UP = [0, 0, 1];
const XA = [1, 0, 0];

const R = A.recorder(P);
const record = R.solid;
const nameFor = R.nameFor;
// Every item goes to the back SVG (under the flames) or the front SVG (over them).
function put(layer, ref, svg, { bias = 0, shapes = [], name, route, chunk, cls = "" } = {}) {
  // Below the firebox floor nothing can be in front of a flame, so the front layer only starts there.
  if (layer === "front" && ref && ref[2] < Z_FLOOR) layer = "back";
  R.put({ piece: "stand", at: ref, bias, svg, shapes, name: name ?? nameFor(`${layer}.item`), route, chunk, layer, cls });
}
const runsOf = (owner) => R.tubes.filter((tube) => tube.owner === owner);
function tubeItems(layer, route, r, { name, tone = "hi", bias = 0, maxLength = 24, spacing = 1.4, owner, gaps = [], caps = true, rims, limp = false, touch } = {}) {
  const id = nameFor(name ?? `${layer}.tube`);
  R.route(id, route, r, { owner: owner ?? id, gaps, rims, limp, touch, piece: "stand" });
  tubePieces(route, r, P, { maxLength, spacing, gaps, caps }).forEach((part, index) =>
    put(layer, part.mid, tubeSvg(part, { tone }), { bias, name: `${id}:${index}`, route: id, chunk: index, shapes: [A.tube(part.points, part.radii)] }),
  );
  return id;
}
function boxAt(layer, plan, z, h, style = {}, { extra = "", inner = "", bias = 0, bevel = 0.5, steps = 3, name, owner, cls } = {}) {
  const id = nameFor(name ?? `${layer}.box`);
  const centre = [plan.x + plan.w / 2, plan.y + plan.d / 2, z + h / 2];
  put(layer, centre, S(k.slabOf(plan, z, h, P, steps, bevel), { tone: "mid", ...style, inner }) + extra, { bias, name: id, cls, shapes: [record(A.slab(plan, z, h, { name: id, owner }, steps))] });
  return id;
}
function postAt(layer, x, y, r, z, h, style = {}, { extra = "", inner = "", bias = 0, steps = 24, bevel = 0, name, owner } = {}) {
  const id = nameFor(name ?? `${layer}.post`);
  put(layer, [x, y, z + h / 2], S(k.cylinder(x, y, r, z, h, P, steps, bevel), { tone: "mid", ...style, inner }) + extra, { bias, name: id, shapes: [record(A.cylinder(x, y, r, z, h, { name: id, owner }))] });
  return id;
}
function discAt(layer, F, s0, s1, r, style = {}, { extra = "", inner = "", bias = 0, name, owner, bevel = 0 } = {}) {
  const id = nameFor(name ?? `${layer}.disc`);
  put(layer, G.add3(F.o, G.mul3(F.a, (s0 + s1) / 2)), S(G.disc(s0, s1, r, F, P, { bevel }), { tone: "hi", ...style, inner }) + extra, { bias, name: id, shapes: [record(A.disc(F, s0, s1, r, { name: id, owner }))] });
  return id;
}
function turned(layer, F, profile, style = {}, { extra = "", inner = "", bias = 0, name, owner, smooth, rims } = {}) {
  const id = nameFor(name ?? `${layer}.turned`);
  const opts = {};
  if (smooth !== undefined) opts.smooth = smooth;
  if (rims) opts.rims = rims;
  const mid = (profile[0][0] + profile[profile.length - 1][0]) / 2;
  const shape = record(A.solid(F, profile, { name: id, owner, ...(smooth && smooth.radius ? { radius: smooth.radius } : {}) }));
  put(layer, G.add3(F.o, G.mul3(F.a, mid)), S(G.solidOf(profile, F, P, opts), { tone: "hi", ...style, inner }) + extra, { bias, name: id, shapes: [shape] });
  return shape;
}
function ballAt(layer, centre, r, { tone = "hi", bias = 0, name, owner } = {}) {
  const id = nameFor(name ?? `${layer}.ball`);
  put(layer, centre, S(G.sphereOf(centre, r, P, { steps: G.stepsFor(r, 32) }), { tone }), { bias, name: id, shapes: [record(A.ball(centre, r, { name: id, owner }))] });
}
function flangeAt(layer, centre, axis, r, thick, { bolts = 8, tone = "hi", bias = 0, name, owner } = {}) {
  const F = G.frameAlong(centre, axis);
  const face = G.dot3(F.a, V) > 0 ? thick / 2 : -thick / 2;
  const extra = Math.abs(G.dot3(F.a, V)) > 0.12 && bolts ? Dots(G.dotsOf(F, face, r * 0.74, bolts, P, { all: true }), { size: 0.42, tone: "mid" }) : "";
  return discAt(layer, F, -thick / 2, thick / 2, r, { tone }, { extra, bias, name, owner });
}
// A pipe from port to port: filleted legs, a flange on each flanged end, gapped under its own collars.
const alongOf = (line, point) => {
  let best = 0, dist = Infinity;
  const total = G.pathLength(line);
  for (let s = 0; s <= total; s += 0.05) {
    const d = G.len3(G.sub3(G.pointAlong(line, s), point));
    if (d < dist) (dist = d), (best = s);
  }
  return best;
};
function pipe(layer, control, r, { bend = 2.6, tone = "hi", flanges = [true, true], flangeR = 1.6, bands = [], maxLength = 24, name, gaps: extra = [], caps, holes = [], clamps = [] } = {}) {
  const line = G.fillet(control, Math.max(r * bend, 3), r > 3 ? 20 : 12, { P, tube: r });
  const total = G.pathLength(line);
  for (const [point, half] of holes) {
    const along = alongOf(line, point);
    extra = [...extra, [along - half - 0.04, along + half + 0.04]];
  }
  const collars = [];
  [[0, -1], [total, 1]].forEach(([along, sign], index) => {
    if (!flanges[index]) return;
    const thick = Math.max(1, r * 0.55);
    const tangent = G.tangentAlong(line, along);
    collars.push({ kind: "flange", centre: G.add3(G.pointAlong(line, along), G.mul3(tangent, (-sign * thick) / 2)), tangent, radius: r * flangeR, thick, gap: sign < 0 ? [0, thick] : [total - thick, total] });
  });
  for (const point of clamps) {
    const along = alongOf(line, point);
    const thick = r * 2;
    collars.push({ kind: "clamp", centre: G.pointAlong(line, along), tangent: G.tangentAlong(line, along), radius: r * 1.3, thick, gap: [along - thick / 2, along + thick / 2] });
  }
  for (const share of bands) {
    const along = total * share;
    const thick = Math.max(0.9, r * 0.6);
    collars.push({ kind: "band", centre: G.pointAlong(line, along), tangent: G.tangentAlong(line, along), radius: r * 1.2, thick, gap: [along - thick / 2, along + thick / 2] });
  }
  const gaps = [...collars.map(({ gap }) => gap), ...extra];
  const owner = tubeItems(layer, line, r, { name: name ?? `${layer}.pipe`, tone, maxLength, gaps, caps, rims: flanges.map((f) => (f ? r * flangeR : r)) });
  for (const { kind, centre, tangent, radius, thick } of collars) flangeAt(layer, centre, tangent, radius, thick, { bolts: kind === "flange" && r > 2.5 ? 8 : 0, tone: kind === "flange" ? tone : "mid", name: `${owner}.${kind}`, owner });
  line.owner = owner;
  line.total = total;
  return line;
}
// A nozzle standing out of a pipe or vessel: a saddle pad whose base follows the host's surface, ending flat at `reach` from `base` (on the host's axis).
function nozzle(layer, base, outward, a, reach, { host, tone = "hi", name, bias = 0.1 } = {}) {
  const hosts = [host].flat();
  const inside = (p) => hosts.some((shape) => A.sdf(shape, p) < 0);
  const axis = G.unit3(outward);
  const F = G.frameAlong(base, axis);
  const start = (angle) => {
    let lo = 0;
    let hi = reach;
    for (let step = 0; step < 40; step++) {
      const mid = (lo + hi) / 2;
      if (inside(G.pointOf(F, mid, a, angle))) lo = mid;
      else hi = mid;
    }
    return hi;
  };
  const low = Math.min(...Array.from({ length: 48 }, (_, index) => start((index / 48) * Math.PI * 2)));
  const id = nameFor(name ?? "nozzle");
  const face = G.dot3(axis, V) > 0.15 ? Ln(G.circleOf(F, reach, a * 0.55, P, 16), { tone: "faint" }) : "";
  put(layer, G.add3(base, G.mul3(axis, (low + reach) / 2)), S(G.saddleOf(F, a, start, reach, P), { tone }) + face, { bias, name: id, shapes: [record(A.disc(F, low - 0.05, reach, a, { name: id, seated: true, cut: hosts }))] });
  return G.add3(base, G.mul3(axis, reach));
}
// A welded end cap closing a pipe at `end`, pointing along `axis`.
function capAt(layer, end, axis, r, { name } = {}) {
  const F = G.frameAlong(end, axis);
  const prof = Array.from({ length: 9 }, (_, i) => {
    const t = (i / 8) * (Math.PI / 2);
    return [r * 0.8 * Math.sin(t), r * Math.cos(t), i && i < 8 ? 1 : 0];
  });
  return turned(layer, F, [[0, 0], [0, r], ...prof.slice(1)], { tone: "hi" }, { name: name ?? "cap" });
}

// ---------- the base -------------------------------------------------------------------------------------------
const back = [];
back.push(`<path class="iso-halo" d="${k.haloOf(PLATE, -PLATE_H - FOOT_H, PLATE_H, P)}"/>`);
const byDepth = (points) => [...points].sort((a, b) => k.depthOf([a[0], a[1], 0], P) - k.depthOf([b[0], b[1], 0], P));
for (const [x, y] of byDepth([...k.corners(PLATE, 24), [PLATE.x + PLATE.w / 2, PLATE.y + 24], [PLATE.x + PLATE.w / 2, PLATE.y + PLATE.d - 24]])) {
  back.push(S(k.cylinder(x, y, 8, -PLATE_H - FOOT_H, 1.8, P, 28), { tone: "lo" }));
  back.push(S(k.cylinder(x, y, 6.2, -PLATE_H - FOOT_H + 1.8, FOOT_H - 1.8, P, 28), { tone: "mid" }));
}
record(A.slab(PLATE, -PLATE_H, PLATE_H, { name: "stand.plate", ground: true }, 8));
back.push(S(k.slabOf(PLATE, -PLATE_H, PLATE_H, P, 8, 1.6), { tone: "mid", inner: Ln(k.sideSeam(PLATE, -PLATE_H / 2, P, 8), { tone: "faint" }) }));
back.push(Ln(k.planOutline(k.insetPlan(PLATE, 5), 0, P), { tone: "lo" }));
const screws = k.corners(PLATE, 11);
back.push(Ln(screws.map(([x, y]) => k.ring(x, y, 2.4, 0, P, 16)).join(""), { tone: "lo" }), Dots(screws.map(([x, y]) => at([x, y, 0])), { size: 0.5 }));
const STRIP = { x: PLATE.x + 20, y: PLATE.y + PLATE.d - 16, w: 250, d: 7, r: 1 };
back.push(S(k.slabOf(STRIP, 0, 0.6, P, 3), { tone: "lo", crease: "none" }));
const ticks = k.topTicks(STRIP.x + 5, STRIP.x + STRIP.w - 5, 5, 5, STRIP.y + 0.8, 0.6, [2, 3.8], P);
back.push(Ln(ticks.minor, { tone: "lo" }), Ln(ticks.major, { tone: "mid" }));
back.push(Dots([at([STRIP.x + 2.5, STRIP.y + 3.5, 0.6]), at([STRIP.x + STRIP.w - 2.5, STRIP.y + 3.5, 0.6])], { size: 0.45 }));
const LABEL = { x: PLATE.x + PLATE.w - 50, y: PLATE.y + PLATE.d - 20, w: 44, d: 12, r: 1.5 };
back.push(S(k.slabOf(LABEL, 0, 0.8, P, 4), { tone: "lo", crease: "none" }));
back.push(Ln(k.planOutline(k.insetPlan(LABEL, 1.6), 0.8, P), { tone: "faint" }));
back.push(Ln([[6, 30], [6, 22], [6, 26]].map(([dx, len], i) => k.lineOnTop([LABEL.x + dx, LABEL.y + 3.6 + i * 2.4], [LABEL.x + dx + len, LABEL.y + 3.6 + i * 2.4], 0.8, P)).join(""), { tone: "lo", free: true }));
back.push(Dots([at([LABEL.x + 2.8, LABEL.y + LABEL.d / 2, 0.8]), at([LABEL.x + LABEL.w - 2.8, LABEL.y + LABEL.d / 2, 0.8])], { size: 0.45 }));

// ---------- steel under the firebox ----------------------------------------------------------------------------
const BEAM_Z = Z_FLOOR - 6;
for (const x of COLUMNS)
  for (const y of [-34, 34]) {
    const base = { x: x - 6, y: y - 6, w: 12, d: 12, r: 1.2 };
    boxAt("back", base, 0, 2, {}, { name: "stand.column-base", extra: Dots(k.corners(base, 2.2).map(([px, py]) => at([px, py, 2])), { size: 0.42 }) });
    boxAt("back", { x: x - 3.5, y: y - 3.5, w: 7, d: 7, r: 0.6 }, 2, BEAM_Z - 2, {}, { name: "stand.column", inner: Ln([24, 48, 72].map((z) => k.sideSeam({ x: x - 3.5, y: y - 3.5, w: 7, d: 7, r: 0.6 }, z, P, 3)).join(""), { tone: "faint" }) });
  }
for (const y of [-34, 34]) boxAt("back", { x: BOX.x, y: y - 3.5, w: BOX.w, d: 7, r: 0.6 }, BEAM_Z, 6, {}, { name: "stand.beam", extra: Dots([-110, -75, -15, 15, 75, 110].map((x) => at([x, y + 3.5, BEAM_Z + 3]) ).filter(() => y > 0), { size: 0.4 }) });
for (const x of COLUMNS) boxAt("back", { x: x - 3, y: -30.5, w: 6, d: 61, r: 0.6 }, BEAM_Z, 6, {}, { name: "stand.crossbeam" });

// ---------- the firebox, cut open along its long side ----------------------------------------------------------
const CASING = 1.6;
const floorPlan = { x: BOX.x, y: BOX.y, w: BOX.w, d: BOX.d, r: 0.8 };
boxAt("back", floorPlan, Z_FLOOR, WALL, { tone: "mid" }, { name: "box.floor", cls: "cav", steps: 2, inner: Ln(k.sideSeam(floorPlan, Z_FLOOR + CASING, P, 2), { tone: "faint" }) });
const backWall = { x: BOX.x, y: BOX.y, w: BOX.w - WALL, d: WALL, r: 0.4 };
// Refractory courses on the two inner faces we can see, each running edge to edge.
const COURSES = [];
for (let z = Z_IN + 16; z < Z_ROOF - 4; z += 16) COURSES.push(z);
const backCourses = COURSES.map((z) => k.segment([BOX.x + WALL, BOX.y + WALL, z], [BOX.x + BOX.w - WALL, BOX.y + WALL, z], P)).join("");
const leftCourses = COURSES.map((z) => k.pathOf([at([BOX.x + WALL, BOX.y + WALL, z]), at([BOX.x + WALL, BOX.y + BOX.d, z]), at([BOX.x, BOX.y + BOX.d, z])])).join("");
boxAt("back", backWall, Z_IN, Z_ROOF - Z_IN, { tone: "mid" }, { name: "box.back-wall", cls: "cav", steps: 2, bevel: 0, inner: Ln(backCourses, { tone: "faint" }) });
const leftWall = { x: BOX.x, y: BOX.y + WALL, w: WALL, d: BOX.d - WALL, r: 0.4 };
boxAt("back", leftWall, Z_IN, Z_ROOF - Z_IN, { tone: "mid" }, { name: "box.left-wall", cls: "cav", steps: 2, bevel: 0, inner: Ln(leftCourses, { tone: "faint" }) });
// Flue tunnels on the floor: the burnt gas leaves the firebox low, through the slotted walls of these refractory tunnels.
for (const y of [-22, 22]) {
  const plan = { x: BOX.x + WALL, y: y - 5, w: BOX.w - 2 * WALL, d: 10, r: 0.6 };
  const slots = [];
  for (let x = -96; x <= 96; x += 12) slots.push(k.planOutline({ x: x - 2.6, y: y - 5.01, w: 5.2, d: 0.02, r: 0 }, 0, P));
  const face = [];
  for (let x = -99; x <= 99; x += 12) face.push(k.segment([x, y + 5, Z_IN + 2.2], [x + 6, y + 5, Z_IN + 2.2], P) + k.segment([x + 6, y + 5, Z_IN + 2.2], [x + 6, y + 5, Z_IN + 6.2], P) + k.segment([x + 6, y + 5, Z_IN + 6.2], [x, y + 5, Z_IN + 6.2], P) + k.segment([x, y + 5, Z_IN + 6.2], [x, y + 5, Z_IN + 2.2], P));
  boxAt("back", plan, Z_IN, 9, { tone: "mid" }, { name: "box.flue-tunnel", cls: "cav", steps: 2, bevel: 0.4, extra: Ln(face.join(""), { tone: "lo" }) });
}

// The near end wall (+x), roof and their steel: drawn over the flames.
const rightWall = { x: BOX.x + BOX.w - WALL, y: BOX.y, w: WALL, d: BOX.d, r: 0.4 };
const BUCKSTAYS = [-34, -24, 3, 34];
const roofPlan = { x: BOX.x, y: BOX.y, w: BOX.w, d: BOX.d, r: 0.8 };
const wallSeams = [Z_IN + 50, Z_IN + 100].map((z) => k.pathOf([at([BOX.x + BOX.w, BOX.y, z]), at([BOX.x + BOX.w, BOX.y + BOX.d, z]), at([BOX.x + BOX.w - CASING, BOX.y + BOX.d, z])])).join("");
const cutLine = k.segment([BOX.x + BOX.w - CASING, BOX.y + BOX.d, Z_IN], [BOX.x + BOX.w - CASING, BOX.y + BOX.d, Z_ROOF], P);
boxAt("front", rightWall, Z_IN, Z_ROOF - Z_IN, { tone: "mid" }, { name: "box.right-wall", steps: 2, bevel: 0, inner: Ln(wallSeams, { tone: "faint" }) + Ln(cutLine, { tone: "lo" }) });
for (const y of BUCKSTAYS) boxAt("front", { x: BOX.x + BOX.w, y: y - 2, w: 3, d: 4, r: 0.3 }, Z_FLOOR, Z_TOP - Z_FLOOR, { tone: "mid" }, { name: "box.buckstay", steps: 2, bevel: 0.3 });
// Peep doors on the end wall: the operators look at the tubes through these.
for (const z of [Z_IN + 38, Z_IN + 96]) {
  const y0 = 17;
  const face = BOX.x + BOX.w;
  const door = k.extrude([[face, y0], [face + 2, y0], [face + 2, y0 + 10], [face, y0 + 10]], z - 5, 10, P, { bevel: 0.3 });
  const id = nameFor("box.peep-door");
  const hinge = [face + 2, y0 + 1.2];
  put("front", [face + 1, y0 + 5, z], S(door, { tone: "hi" }) + Ln(k.segment([face + 2, y0 + 2, z - 3], [face + 2, y0 + 8, z - 3], P) + k.segment([face + 2, y0 + 8, z - 3], [face + 2, y0 + 8, z + 3], P) + k.segment([face + 2, y0 + 8, z + 3], [face + 2, y0 + 2, z + 3], P) + k.segment([face + 2, y0 + 2, z + 3], [face + 2, y0 + 2, z - 3], P), { tone: "lo" }) + Dots([at([face + 2, y0 + 8.4, z]), at([...hinge, z - 4]), at([...hinge, z + 4])], { size: 0.5 }), { name: id, shapes: [record(A.box([face, y0, z - 5], [face + 2, y0 + 10, z + 5], { name: id }))] });
}
const roofCut = k.segment([BOX.x, BOX.y + BOX.d, Z_TOP - CASING], [BOX.x + BOX.w, BOX.y + BOX.d, Z_TOP - CASING], P) + k.segment([BOX.x + BOX.w, BOX.y + BOX.d, Z_TOP - CASING], [BOX.x + BOX.w, BOX.y, Z_TOP - CASING], P);
const roofJoints = [-57.5, 0, 57.5].map((x) => k.segment([x, BOX.y, Z_TOP], [x, BOX.y + BOX.d, Z_TOP], P) + k.segment([x, BOX.y + BOX.d, Z_TOP], [x, BOX.y + BOX.d, Z_TOP - CASING], P)).join("");
boxAt("front", roofPlan, Z_ROOF, WALL, { tone: "mid" }, { name: "box.roof", steps: 2, bevel: 0.8, inner: Ln(roofCut, { tone: "faint" }), extra: Ln(roofJoints, { tone: "faint" }) });
const floorCut = k.segment([BOX.x, BOX.y + BOX.d, Z_FLOOR + CASING], [BOX.x + BOX.w, BOX.y + BOX.d, Z_FLOOR + CASING], P);
back.push(); // floor seam drawn as its inner
void floorCut;

// A handrail along the open edge of the roof: square posts, with a top rail and a knee rail ending on their faces.
{
  const RAIL_Y = BOX.y + BOX.d - 2.4;
  const POSTS = [-110, -78, -46, -14, 18, 50, 82, 110];
  const H1 = 13;
  const half = 0.8;
  for (const x of POSTS) {
    boxAt("front", { x: x - 1.6, y: RAIL_Y - 1.6, w: 3.2, d: 3.2, r: 0.3 }, Z_TOP, 0.8, { tone: "mid" }, { name: "rail.foot", steps: 2, bevel: 0.2 });
    boxAt("front", { x: x - half, y: RAIL_Y - half, w: 2 * half, d: 2 * half, r: 0.2 }, Z_TOP + 0.8, H1 - 0.8, { tone: "mid" }, { name: "rail.post", steps: 2, bevel: 0 });
  }
  for (let i = 0; i < POSTS.length - 1; i++)
    for (const z of [Z_TOP + H1 - 1.2, Z_TOP + 6.5]) pipe("front", [[POSTS[i] + half, RAIL_Y, z], [POSTS[i + 1] - half, RAIL_Y, z]], 0.5, { flanges: [false, false], tone: "mid", name: "rail", maxLength: 40 });
}

// ---------- catalyst tubes -------------------------------------------------------------------------------------
const PELLETS = [];
for (const x of TUBES) {
  const cut = x === CUT;
  // Below the floor: the outlet end, closed by a reducer.
  const BF = G.frameOf([x, 0, 0], UP, XA, [0, 1, 0]);
  turned("back", BF, [[TUBE_BOTTOM - 4, 0], [TUBE_BOTTOM - 4, 2.6], [TUBE_BOTTOM, TUBE_R, 1], [Z_FLOOR, TUBE_R]], { tone: "hi" }, { name: "tube.outlet-end", smooth: false });
  // Inside the firebox.
  const id = nameFor("tube.body");
  if (!cut) {
    put("back", [x, 0, (Z_IN + Z_ROOF) / 2], S(k.cylinder(x, 0, TUBE_R, Z_IN, Z_ROOF - Z_IN, P, 36), { tone: "hi", crease: "none", inner: Ln([Z_IN + 32, Z_IN + 64, Z_IN + 96].map((z) => k.sideArc(x, 0, TUBE_R, z, P, 24)).join(""), { tone: "faint" }) }), { name: id, cls: "hot", shapes: [record(A.cylinder(x, 0, TUBE_R, Z_IN, Z_ROOF - Z_IN, { name: id }))] });
  } else {
    // The cut tube: its near half removed over the middle of its length, showing the nickel catalyst rings inside.
    const z0 = Z_IN + 22;
    const z1 = Z_ROOF - 14;
    const wall = 0.9;
    const rIn = TUBE_R - wall;
    const lo = S(k.cylinder(x, 0, TUBE_R, Z_IN, z0 - Z_IN, P, 36), { tone: "hi", crease: "none" });
    const hi = S(k.cylinder(x, 0, TUBE_R, z1, Z_ROOF - z1, P, 36), { tone: "hi", crease: "none" });
    const [ux, uy] = [-Math.sin(AZIMUTH * DEG), Math.cos(AZIMUTH * DEG)];
    const edge = (sign, r) => [x + sign * ux * r, sign * uy * r];
    const sides = (sign) => [at([...edge(sign, rIn), z0]), at([...edge(sign, TUBE_R), z0]), at([...edge(sign, TUBE_R), z1]), at([...edge(sign, rIn), z1])];
    const inside = k.pathOf([at([...edge(-1, rIn), z0]), at([...edge(1, rIn), z0]), at([...edge(1, rIn), z1]), at([...edge(-1, rIn), z1])], true);
    const backArc = (z) => {
      const pts = [];
      for (let i = 0; i <= 24; i++) {
        const t = (AZIMUTH + 90 + (i / 24) * 180) * DEG;
        pts.push(at([x + rIn * Math.cos(t), rIn * Math.sin(t), z]));
      }
      return pts;
    };
    // Rings packed in staggered layers, each seen from its own height; drawn far to near.
    const pellets = [];
    for (let z = z0 + 1.6, row = 0; z < z1 - 1; z += 2.6, row++) {
      for (let j = -1; j <= 1; j++) {
        const along = (j + (row % 2 ? 0.5 : 0) - 0.25) * 2.7;
        if (Math.abs(along) > rIn - 1.2) continue;
        const cx = x + ux * along;
        const cy = uy * along;
        const tilt = ((row * 7 + j * 3) % 5) - 2;
        pellets.push({ c: [cx, cy, z + tilt * 0.12], ring: 1.15 });
      }
    }
    const pelletSvg = pellets.map(({ c, ring }) => `<path class="cat" d="${k.ring(c[0], c[1], ring, c[2], P, 14)}"/><path class="cat-hole" d="${k.ring(c[0], c[1], 0.42, c[2], P, 10)}"/>`).join("");
    PELLETS.push(...pellets);
    const face = (sign) => k.pathOf(sides(sign), true);
    const rimLo = k.pathOf([...backArc(z0)], false);
    const rimHi = k.pathOf([...backArc(z1)], false);
    const cutSvg = `<defs><clipPath id="smr-cut"><path d="${inside}"/></clipPath></defs>` +
      lo + hi +
      `<path class="cat-bed" d="${inside}"/>` +
      `<g clip-path="url(#smr-cut)">${pelletSvg}</g>` +
      `<path class="iso-shade" data-shade="1" d="${face(-1)}"/><path class="iso-shade" data-shade="2" d="${face(1)}"/>` +
      Ln(face(-1) + face(1), { tone: "lit" }) +
      Ln(rimLo + rimHi, { tone: "lo" }) +
      Ln(k.sideArc(x, 0, TUBE_R, z0, P, 24) + k.sideArc(x, 0, TUBE_R, z1, P, 24), { tone: "lit" });
    put("back", [x, 0, (Z_IN + Z_ROOF) / 2], cutSvg, { name: id, cls: "hot", shapes: [record(A.cylinder(x, 0, TUBE_R, Z_IN, Z_ROOF - Z_IN, { name: id }))] });
  }
  // Above the roof: the inlet end with its seal box, flange and blind cap.
  const seal = { x: x - 8, y: -8, w: 16, d: 16, r: 1 };
  boxAt("front", seal, Z_TOP, 3, { tone: "mid" }, { name: "tube.seal-box", extra: Dots(k.corners(seal, 2).map(([px, py]) => at([px, py, Z_TOP + 3])), { size: 0.42 }) });
  postAt("front", x, 0, TUBE_R, Z_TOP + 3, TUBE_TOP - Z_TOP - 3, { tone: cut ? "hi" : "hi", crease: "none" }, { name: "tube.inlet-end", steps: 36 });
  postAt("front", x, 0, 8, TUBE_TOP, 2.6, { tone: "hi" }, { name: "tube.flange", steps: 48, bevel: 0.4, extra: Dots(G.dotsOf(G.frameOf([x, 0, 0], UP, XA, [0, 1, 0]), TUBE_TOP + 2.6, 6.6, 8, P, { all: true }), { size: 0.42 }) });
  postAt("front", x, 0, 8, TUBE_TOP + 2.6, CAP_TOP - TUBE_TOP - 2.6, { tone: "hi" }, { name: "tube.cap", steps: 48, bevel: 0.6, extra: Dots(G.dotsOf(G.frameOf([x, 0, 0], UP, XA, [0, 1, 0]), CAP_TOP, 6.6, 8, P, { all: true }), { size: 0.45, tone: "mid" }) + Ln(k.ring(x, 0, 2.6, CAP_TOP, P, 16), { tone: "faint" }) });
}

// ---------- outlet: pigtails into the collector, transfer line to the process-gas boiler -------------------------
const COLL = G.frameOf([0, 0, COLL_Z], XA, [0, 1, 0], UP);
const COLL_X0 = -102;
const COLL_X1 = 108;
const collHead = Array.from({ length: 9 }, (_, i) => {
  const t = (i / 8) * (Math.PI / 2);
  return [COLL_X0 - 3.2 * Math.cos(t), COLL_R * Math.sin(t), i && i < 8 ? 1 : 0];
});
const collector = turned("back", COLL, [[COLL_X0 - 3.2, 0], ...collHead.slice(1), [COLL_X1, COLL_R], [COLL_X1, 0]], { tone: "hi" }, { name: "collector", inner: Ln([-60, 0, 60].map((s) => G.arcOf(COLL, s, COLL_R, P)).join(""), { tone: "faint" }) });
for (const x of TUBES) {
  const top = nozzle("back", [x + 7, 0, COLL_Z], UP, 1.7, COLL_R + 2, { host: collector, name: "collector.nozzle" });
  pipe("back", [[x, 0, TUBE_BOTTOM - 4], [x, 0, TUBE_BOTTOM - 9], [x + 7, 0, TUBE_BOTTOM - 9], top], 1.2, { flanges: [false, false], bend: 3, name: "pigtail-out", maxLength: 12 });
}
// Saddle supports for the collector: flat tops tangent to its underside.
for (const x of [-75, 15, 75]) {
  boxAt("back", { x: x - 5, y: -6, w: 10, d: 12, r: 0.8 }, 0, 3, { tone: "mid" }, { name: "stand.saddle-base", bevel: 0.3, extra: Dots([at([x - 3, -4, 3]), at([x + 3, 4, 3])], { size: 0.4 }) });
  boxAt("back", { x: x - 2.4, y: -2.4, w: 4.8, d: 4.8, r: 0.5 }, 3, COLL_Z - COLL_R - 5, { tone: "mid" }, { name: "stand.saddle-post" });
  boxAt("back", { x: x - 3, y: -5, w: 6, d: 10, r: 0.6 }, COLL_Z - COLL_R - 2, 2, { tone: "mid" }, { name: "stand.saddle", bevel: 0.3 });
}
const COLL_FLANGE = COLL_X1 + 1.5;
discAt("back", G.frameAlong([COLL_FLANGE, 0, COLL_Z], XA), -1.5, 1.5, COLL_R * 1.6, { tone: "hi" }, { name: "collector.flange", extra: Dots(G.dotsOf(G.frameAlong([COLL_FLANGE, 0, COLL_Z], XA), 1.5, COLL_R * 1.2, 8, P, { all: true }), { size: 0.42, tone: "mid" }) });
// The process-gas boiler: a horizontal drum that cools the reformed gas and raises the steam the tubes need.
const DF = G.frameOf([0, 0, DRUM.z], XA, [0, 1, 0], UP);
const head = (from, sign) => Array.from({ length: 13 }, (_, i) => {
  const t = (i / 12) * (Math.PI / 2);
  return [from + sign * 9 * Math.cos(t), DRUM.r * Math.sin(t), i && i < 12 ? 1 : 0];
});
const drumProfile = [[DRUM.x0 - 9, 0], ...head(DRUM.x0, -1).slice(1), ...head(DRUM.x1, 1).reverse().slice(0, -1), [DRUM.x1 + 9, 0]];
const drum = turned("back", DF, drumProfile, { tone: "hi" }, { name: "drum", inner: Ln([DRUM.x0, DRUM.x0 + 22, DRUM.x1 - 22, DRUM.x1].map((s) => G.arcOf(DF, s, DRUM.r, P)).join(""), { tone: "faint" }) });
for (const x of [DRUM.x0 + 8, DRUM.x1 - 8]) {
  boxAt("back", { x: x - 5, y: -14, w: 10, d: 28, r: 1 }, 0, 16, { tone: "lo" }, { name: "stand.drum-pier", bevel: 0.6, inner: Ln(k.sideSeam({ x: x - 5, y: -14, w: 10, d: 28, r: 1 }, 12, P, 3), { tone: "faint" }) });
  boxAt("back", { x: x - 3, y: -12, w: 6, d: 24, r: 0.6 }, 16, 2, { tone: "mid" }, { name: "stand.drum-saddle-base", extra: Dots([at([x, -10, 18]), at([x, 10, 18])], { size: 0.42 }) });
  boxAt("back", { x: x - 2, y: -4, w: 4, d: 8, r: 0.6 }, 18, DRUM.z - DRUM.r - 18, { tone: "mid" }, { name: "stand.drum-saddle" });
}
const drumIn = nozzle("back", [DRUM.x0, 0, DRUM.z], [-1, 0, 0], COLL_R * 1.6, 12, { host: drum, name: "drum.inlet" });
const transfer = pipe("back", [[COLL_FLANGE + 1.5, 0, COLL_Z], drumIn], COLL_R, { flanges: [true, true], name: "transfer-line" });
// The thermowell and dial thermometer on the transfer line read the outlet temperature.
const TW_X = 140;
const twTop = nozzle("back", [TW_X, 0, COLL_Z], UP, 2, COLL_R + 3, { host: runsOf(transfer.owner), name: "transfer-line.thermowell" });
const DIAL_Z = COLL_Z + 20;
postAt("back", TW_X, 0, 1.2, twTop[2], DIAL_Z - twTop[2], { tone: "mid" }, { name: "gauge.stem", steps: 16 });
const GAUGE_R = 9;
const gaugeShape = record(A.cylinder(TW_X, 0, GAUGE_R, DIAL_Z, 5, { name: "gauge.case" }));
const gTicks = k.radialTicks(TW_X, 0, GAUGE_R - 2.4, 40, 5, DIAL_Z + 5, [1, 2.2], P, -135 * DEG, 270 * DEG);
put("back", [TW_X, 0, DIAL_Z + 2.5], S(k.cylinder(TW_X, 0, GAUGE_R, DIAL_Z, 5, P, 64, 0.6), { tone: "hi", crease: "lo" }) + Ln(k.knurl(TW_X, 0, GAUGE_R, DIAL_Z + 2.4, DIAL_Z + 5, 60, P, 0.3), { tone: "lo" }) + Ln(k.ring(TW_X, 0, GAUGE_R - 1.4, DIAL_Z + 5, P, 64), { tone: "lo" }) + Ln(gTicks.minor, { tone: "lo" }) + Ln(gTicks.major, { tone: "mid" }) + `<path class="iso-line" data-tone="lit" data-needle data-free="start" style="stroke-width:1" d=""/>` + Ln(k.ring(TW_X, 0, 1, DIAL_Z + 5, P, 12), { tone: "mid" }), { name: "gauge.case", shapes: [gaugeShape] });
// Gas leaving the boiler goes on to the shift reactors: a flanged outlet on the far head.
const drumOut = nozzle("back", [DRUM.x1, 0, DRUM.z], XA, 3.6, 14, { host: drum, name: "drum.outlet" });
discAt("back", G.frameAlong(G.add3(drumOut, [1, 0, 0]), XA), -1, 1, 5.8, { tone: "hi" }, { name: "drum.outlet-flange", extra: Dots(G.dotsOf(G.frameAlong(G.add3(drumOut, [1, 0, 0]), XA), 1, 4.4, 8, P, { all: true }), { size: 0.4 }) + Ln(G.circleOf(G.frameAlong(G.add3(drumOut, [1, 0, 0]), XA), 1, 2.4, P, 20), { tone: "lo" }) });
// Steam rises from the drum's top, through the steam valve, to the mixing tee on the feed riser.
const STEAM_X = DRUM.x1 - 14;
const STEAM_R = 2;
const steamTop = nozzle("back", [STEAM_X, 0, DRUM.z], UP, STEAM_R * 1.6, DRUM.r + 3, { host: drum, name: "drum.steam-nozzle" });
const TEE = [RISER_X, 0, STEAM_Z];
const TEE_R = 4.8;
const STEAM_VALVE_X = 192;
const steam = pipe("back", [steamTop, [STEAM_X, 0, STEAM_Z], [TEE[0] + Math.sqrt(TEE_R ** 2 - STEAM_R ** 2), 0, STEAM_Z]], STEAM_R, { flanges: [true, false], bend: 3, name: "steam", caps: [true, false], holes: [[[STEAM_VALVE_X, 0, STEAM_Z], STEAM_R * 2.2]] });

// ---------- inlet: natural gas and steam meet in the tee, rise and feed every tube through a pigtail ---------------
ballAt("back", TEE, TEE_R, { name: "feed.tee", tone: "hi" });
const NG_R = 2.4;
const NG_Y = -26;
boxAt("back", { x: RISER_X - 6, y: NG_Y - 6, w: 12, d: 12, r: 1 }, 0, 6, { tone: "mid" }, { name: "stand.ng-block", extra: Dots([at([RISER_X - 4, NG_Y - 4, 6]), at([RISER_X + 4, NG_Y + 4, 6])], { size: 0.42 }) });
pipe("back", [[RISER_X, NG_Y, 6], [RISER_X, NG_Y, STEAM_Z], [RISER_X, -Math.sqrt(TEE_R ** 2 - NG_R ** 2), STEAM_Z]], NG_R, { flanges: [true, false], bend: 3, name: "natural-gas", caps: [true, false] });
const FEED_X0 = -102;
const FEED_SUPPORTS = [-75, -15, 45, 105];
const feed = pipe("front", [[RISER_X, 0, STEAM_Z + Math.sqrt(TEE_R ** 2 - FEED_R ** 2)], [RISER_X, 0, FEED_Z], [FEED_X0, 0, FEED_Z]], FEED_R, { flanges: [false, false], bend: 3.2, name: "feed", maxLength: 22, caps: [false, true], clamps: FEED_SUPPORTS.map((x) => [x, 0, FEED_Z]) });
capAt("front", [FEED_X0, 0, FEED_Z], [-1, 0, 0], FEED_R, { name: "feed.cap" });
const feedHost = runsOf(feed.owner);
// Pipe supports for the inlet header: posts on the roof under the clamp shoes.
for (const x of FEED_SUPPORTS) {
  const r = 1.4;
  const topZ = FEED_Z - Math.sqrt((FEED_R * 1.3) ** 2 - r ** 2);
  boxAt("front", { x: x - 4, y: -4, w: 8, d: 8, r: 0.6 }, Z_TOP, 1.2, { tone: "mid" }, { name: "stand.feed-support-base", bevel: 0.2 });
  postAt("front", x, 0, r, Z_TOP + 1.2, topZ - Z_TOP - 1.2, { tone: "mid" }, { name: "stand.feed-support", steps: 16 });
}
for (const x of TUBES) {
  const bottom = nozzle("front", [x + 8, 0, FEED_Z], [0, 0, -1], 1.7, FEED_R + 2.4, { host: feedHost, name: "feed.nozzle" });
  pipe("front", [bottom, [x + 8, 0, CAP_TOP + 9], [x, 0, CAP_TOP + 9], [x, 0, CAP_TOP]], 1.2, { flanges: [false, false], bend: 3, name: "pigtail-in", maxLength: 12 });
}

// ---------- fuel: riser, valve, U-shaped header and one drop per burner -------------------------------------------
const FUEL_Y = ROWS[1];
const FUEL_X0 = -107;
const FUEL_END = 102;
const FUEL_SUPPORTS = [-94, -34, 26, 86];
boxAt("back", { x: RISER_X - 5, y: FUEL_Y - 5, w: 10, d: 10, r: 1 }, 0, 5, { tone: "mid" }, { name: "stand.fuel-block", extra: Dots([at([RISER_X - 3, FUEL_Y - 3, 5]), at([RISER_X + 3, FUEL_Y + 3, 5])], { size: 0.42 }) });
const FUEL_VALVE_Z = 44;
const fuelRoute = [[RISER_X, FUEL_Y, 5], [RISER_X, FUEL_Y, FUEL_Z], [FUEL_X0, FUEL_Y, FUEL_Z], [FUEL_X0, -FUEL_Y, FUEL_Z], [FUEL_END, -FUEL_Y, FUEL_Z]];
const fuel = pipe("front", fuelRoute, FUEL_R, { flanges: [true, false], bend: 4, name: "fuel", maxLength: 20, caps: [true, true], holes: [[[RISER_X, FUEL_Y, FUEL_VALVE_Z], FUEL_R * 2.2]], clamps: ROWS.flatMap((y) => FUEL_SUPPORTS.map((x) => [x, y, FUEL_Z])) });
capAt("front", [FUEL_END, -FUEL_Y, FUEL_Z], XA, FUEL_R, { name: "fuel.cap" });
for (const y of ROWS)
  for (const x of FUEL_SUPPORTS) {
    const r = 1;
    postAt("front", x, y, r, Z_TOP, FUEL_Z - Math.sqrt((FUEL_R * 1.3) ** 2 - r ** 2) - Z_TOP, { tone: "mid" }, { name: "stand.fuel-support", steps: 14 });
  }
const fuelHosts = ROWS.map(() => runsOf(fuel.owner));
for (const [row, y] of ROWS.entries())
  for (const x of BURNER_X[row]) {
    const z1 = Z_TOP + 8;
    postAt("front", x, y, 6.4, Z_TOP, 1.4, { tone: "mid" }, { name: "burner.plate", steps: 32, extra: Dots(G.dotsOf(G.frameOf([x, y, 0], UP, XA, [0, 1, 0]), Z_TOP + 1.4, 5.7, 6, P, { all: true, phase: 0.3 }), { size: 0.38 }) });
    postAt("front", x, y, 5, Z_TOP + 1.4, z1 - Z_TOP - 1.4, { tone: "hi" }, { name: "burner.windbox", steps: 36, inner: Ln(k.sideArc(x, y, 5, Z_TOP + 5, P, 24), { tone: "faint" }) });
    postAt("front", x, y, 3.4, z1, 2.6, { tone: "hi" }, { name: "burner.register", steps: 28, bevel: 0.3, extra: Ln(k.knurl(x, y, 3.4, z1, z1 + 2.6, 22, P, 0.3), { tone: "lo" }) });
    const top = nozzle("front", [x, y, FUEL_Z], [0, 0, -1], 1.1, FUEL_R + 1.4, { host: fuelHosts[row], name: "fuel.nozzle" });
    pipe("front", [top, [x, y, z1 + 2.6]], 0.6, { flanges: [false, false], name: "fuel-drop", maxLength: 12 });
  }

// ---------- valves with handwheels: fuel (firing) on the riser, steam (S/C) on the steam line ------------------------
function handwheelValve(layer, centre, axis, stem, r, wheelR, name, owner) {
  const F = G.frameAlong(centre, axis);
  const bulge = (x) => r * 1.4 + r * 0.5 * Math.sqrt(Math.max(0, 1 - (x / (r * 1.6)) ** 2));
  const meridian = [[-r * 2.2, 0], [-r * 2.2, r * 1.4], ...Array.from({ length: 13 }, (_, i) => {
    const x = r * 1.6 * Math.sin(((i - 6) / 6) * (Math.PI / 2));
    return [x, bulge(x), i && i < 12 ? 1 : 0];
  }), [r * 2.2, r * 1.4], [r * 2.2, 0]];
  const id = nameFor(`${name}.body`);
  put(layer, centre, S(G.lathe(meridian, F, P, { steps: 36, smooth: { rows: 3 } }), { tone: "hi" }) + Dots([...G.dotsOf(F, -r * 2.2, r * 1.15, 6, P, { all: true }), ...G.dotsOf(F, r * 2.2, r * 1.15, 6, P, { all: true })], { size: 0.38, tone: "mid" }), { name: id, shapes: [record(A.body(F, meridian, { name: id, owner }))] });
  const SF = G.frameAlong(centre, stem);
  const s0 = r * 1.85 - 0.3;
  const bonnet = [[s0, 0], [s0, r * 0.9], [s0 + r * 1.6, r * 0.9], [s0 + r * 1.6, r * 0.6], [s0 + r * 3.6, r * 0.6], [s0 + r * 3.6, 0]];
  turned(layer, SF, bonnet, { tone: "mid" }, { name: `${name}.bonnet`, owner });
  const s1 = s0 + r * 3.6;
  const s2 = s1 + r * 1.6;
  turned(layer, SF, [[s1, 0], [s1, 0.45], [s2 + 0.9, 0.45], [s2 + 0.9, 0]], { tone: "hi" }, { name: `${name}.stem`, owner });
  const WF = { o: G.pointOf(SF, s2, 0, 0), a: SF.a, u: SF.u, v: SF.v };
  const rim = G.disc(-0.55, 0.55, wheelR, WF, P);
  const hub = G.disc(-0.9, 0.9, 1.1, WF, P);
  const wid = nameFor(`${name}.wheel`);
  const shapes = () => [
    record(A.ring(WF, -0.55, 0.55, wheelR - 0.9, wheelR, { name: wid, owner })),
    record(A.disc(WF, -0.9, 0.9, 1.1, { name: `${wid}.hub`, owner })),
    ...[0, 1, 2].map((i) => record(A.tube([G.pointOf(WF, 0, 1, (i * 2 * Math.PI) / 3), G.pointOf(WF, 0, wheelR - 0.6, (i * 2 * Math.PI) / 3)], 0.35, { name: `${wid}.spoke`, owner }))),
  ];
  return { WF, wheelR, wid, layer, rim, hub, shapes };
}
const wheels = [
  { ...handwheelValve("front", [RISER_X, FUEL_Y, FUEL_VALVE_Z], UP, [1, 0, 0], FUEL_R, 6.2, "fuel-valve", fuel.owner), drive: "fire" },
  { ...handwheelValve("back", [STEAM_VALVE_X, 0, STEAM_Z], XA, UP, STEAM_R, 6.6, "steam-valve", steam.owner), drive: "steam" },
];
const spokeD = (wheel, turn) => {
  const { WF, wheelR } = wheel;
  let d = "";
  for (let i = 0; i < 3; i++) {
    const a = turn + (i * 2 * Math.PI) / 3;
    d += k.pathOf([at(G.pointOf(WF, 0, 1.1, a)), at(G.pointOf(WF, 0, wheelR - 0.6, a))]);
  }
  return d;
};
for (const wheel of wheels) put(wheel.layer, wheel.WF.o, `<g data-wheel="${wheel.drive}">${S(wheel.rim, { tone: "hi", lit: true })}<path class="iso-line" data-tone="lit" data-spokes d="${spokeD(wheel, 0)}" style="stroke-width:1"/>${S(wheel.hub, { tone: "hi" })}</g>`, { name: wheel.wid, bias: 0.4, shapes: wheel.shapes() });

// ---------- the analyzer: a sample line from the transfer line to a box with four bar windows ----------------------
boxAt("back", ANALYZER, 0, ANALYZER_H, { tone: "mid" }, { name: "stand.analyzer", bevel: 0.6, inner: Ln(k.sideSeam(ANALYZER, ANALYZER_H - 6, P, 3), { tone: "faint" }) });
const GAS = ["H2", "CO", "CO2", "CH4"];
const BAR = { y: ANALYZER.y + ANALYZER.d, x0: ANALYZER.x + 7, gap: 9.6, w: 5.2, z0: 5, z1: ANALYZER_H - 10 };
const sideM = k.sideMatrix([0, BAR.y], 0, P, "left");
let barsSvg = `<g transform="${sideM}">`;
GAS.forEach((gas, i) => {
  const x = BAR.x0 + i * BAR.gap;
  barsSvg += `<rect class="bar-window" x="${x}" y="${-BAR.z1}" width="${BAR.w}" height="${BAR.z1 - BAR.z0}" rx="0.8"/>`;
  barsSvg += `<rect class="bar-fill" data-bar="${gas}" x="${x + 0.9}" y="${-BAR.z0 - 1}" width="${BAR.w - 1.8}" height="1" rx="0.4"/>`;
});
barsSvg += `</g>`;
const barTicks = [];
for (let i = 0; i <= 10; i++) {
  const z = BAR.z0 + ((BAR.z1 - BAR.z0) * i) / 10;
  barTicks.push(k.segment([BAR.x0 - 1.6, BAR.y, z], [BAR.x0 - 1.6 - (i % 5 ? 1.4 : 2.8), BAR.y, z], P));
}
const ruleBar = k.segment([BAR.x0 - 1.6, BAR.y, BAR.z0], [BAR.x0 - 1.6, BAR.y, BAR.z1], P);
const lamp = at([ANALYZER.x + ANALYZER.w - 5, BAR.y, ANALYZER_H - 4]);
const faceId = nameFor("analyzer.face");
put("back", [ANALYZER.x + ANALYZER.w / 2, BAR.y + 0.1, ANALYZER_H / 2], barsSvg + Ln(ruleBar + barTicks.join(""), { tone: "lo" }) + Dots([at([ANALYZER.x + 2.5, BAR.y, 2.5]), at([ANALYZER.x + ANALYZER.w - 2.5, BAR.y, 2.5]), at([ANALYZER.x + 2.5, BAR.y, ANALYZER_H - 2.5]), at([ANALYZER.x + ANALYZER.w - 2.5, BAR.y, ANALYZER_H - 2.5])], { size: 0.45 }) + `<circle class="smr-lamp" cx="${lamp[0].toFixed(1)}" cy="${lamp[1].toFixed(1)}" r="1.2"/>`, { bias: 0.5, name: faceId, shapes: [record(A.box([ANALYZER.x + 1, BAR.y, 1], [ANALYZER.x + ANALYZER.w - 1, BAR.y + 0.05, ANALYZER_H - 1], { name: faceId }))] });
const SAMPLE_X = 126;
const sampleTop = nozzle("back", [SAMPLE_X, 0, COLL_Z], [0, 1, 0], 1, COLL_R + 2.5, { host: runsOf(transfer.owner), name: "transfer-line.sample" });
pipe("back", [sampleTop, [SAMPLE_X, 30, COLL_Z], [SAMPLE_X, 30, ANALYZER_H - 10], [ANALYZER.x + 10, 30, ANALYZER_H - 10], [ANALYZER.x + 10, ANALYZER.y, ANALYZER_H - 10]], 0.7, { flanges: [false, false], bend: 4, name: "sample-line", maxLength: 14 });

// ---------- flames: one per burner, firing down along the tubes -------------------------------------------------
const FLAME_TOP = Z_ROOF;
const FLAME = { r: 4.4, min: 46, max: 104 };
const flameSvg = (x, y) => {
  // Fallback flame: the silhouette of a cone hanging from the burner throat, at unit length; live code scales it.
  const pts = [];
  const len = 1;
  for (let i = 0; i <= 16; i++) {
    const t = i / 16;
    const r = FLAME.r * Math.pow(1 - t, 0.6);
    pts.push([t, r]);
  }
  const left = pts.map(([t, r]) => at([x - r * Math.sin(AZIMUTH * DEG), y + r * Math.cos(AZIMUTH * DEG), FLAME_TOP - t * len * 60]));
  const right = pts.map(([t, r]) => at([x + r * Math.sin(AZIMUTH * DEG), y - r * Math.cos(AZIMUTH * DEG), FLAME_TOP - t * len * 60])).reverse();
  return k.pathOf([...left, ...right], true);
};
const flames = [];
for (const [row, y] of ROWS.entries()) for (const x of BURNER_X[row]) flames.push({ x, y, origin: at([x, y, FLAME_TOP]), d: flameSvg(x, y), row: y < 0 ? "back" : "front" });

// ---------- order, layers and page ------------------------------------------------------------------------------
A.settle(R, P);
R.items.sort((a, b) => a.key - b.key);
const itemSvg = (item) => `<g class="it${item.cls ? ` ${item.cls}` : ""}" data-k="${item.key.toFixed(2)}">${item.svg}</g>`;
const flameFallback = (row) => flames.filter((f) => f.row === row).map((f) => `<path class="fl" data-flame d="${f.d}" style="transform-origin:${f.origin[0].toFixed(1)}px ${f.origin[1].toFixed(1)}px"/>`).join("");
const backItems = R.items.filter((item) => item.layer === "back");
const tubeKey = Math.min(...backItems.filter((item) => item.name.startsWith("tube.body")).map((item) => item.key));
const backBody = [
  `<defs><linearGradient id="smr-flame" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--smr-flame-0)"/><stop offset=".25" style="stop-color:var(--smr-flame-1)"/><stop offset=".7" style="stop-color:var(--smr-flame-2)"/><stop offset="1" style="stop-color:var(--smr-flame-3)"/></linearGradient></defs>`,
  ...back,
  ...backItems.filter((item) => item.key < tubeKey).map(itemSvg),
  `<g class="fl-row" data-row="back">${flameFallback("back")}</g>`,
  ...backItems.filter((item) => item.key >= tubeKey).map(itemSvg),
  `<g class="fl-row" data-row="front">${flameFallback("front")}</g>`,
];
const LABEL_TEXT =
  "A top-fired steam methane reformer, cut open along its long side. Seven catalyst tubes hang through the roof of a refractory-lined firebox; twelve burners on the roof fire down between them. Natural gas and steam meet in a tee, rise to an inlet header and enter each tube through a pigtail; the reformed gas leaves the tube bottoms into a collector and a transfer line to a process-gas boiler, which raises the steam. One tube is cut open to show its nickel catalyst rings.";
const backSvg = k.figureSvg({ width: W, height: H, label: LABEL_TEXT, body: backBody, className: "smr-back" });
const frontSvg = `<svg xmlns="http://www.w3.org/2000/svg" class="iso-svg smr-layer smr-front" viewBox="0 0 ${W} ${H}" aria-hidden="true">${R.items.filter((item) => item.layer === "front").map(itemSvg).join("")}</svg>`;

const unit = (v) => {
  const o = at([0, 0, 0]);
  const p = at(v);
  return [p[0] - o[0], p[1] - o[1]];
};
const TABLE = [];
for (let s = 2.5; s <= 4.5001; s += 0.25) for (let t = T_MIN; t <= T_MAX; t += 10) TABLE.push([s, t, outlet(t, s)]);
const DATA = {
  W,
  H,
  camera: glCamera(P),
  tubes: TUBES,
  tubeR: TUBE_R,
  rows: ROWS,
  flameTop: FLAME_TOP,
  flame: FLAME,
  box: { x0: BOX.x + WALL, x1: BOX.x + BOX.w - WALL, y0: BOX.y + WALL, y1: BOX.y + BOX.d, z0: Z_IN, z1: Z_ROOF },
  flames: flames.map((f) => ({ x: f.x, y: f.y, origin: f.origin })),
  wheels: wheels.map((w) => ({ drive: w.drive, o: w.WF.o, a: w.WF.a, u: w.WF.u, v: w.WF.v, r: w.wheelR })),
  gauge: { c: [TW_X, 0, DIAL_Z + 5], r: GAUGE_R - 3.2 },
  bars: { x0: BAR.x0, gap: BAR.gap, w: BAR.w, z0: BAR.z0, z1: BAR.z1, gases: GAS },
  pressure: PRESSURE,
  tMin: T_MIN,
  tMax: T_MAX,
};
const live = readFileSync(join(HERE, "live.js"), "utf8").replace("__DATA__", JSON.stringify(DATA)).replace("__MODEL__", readFileSync(join(HERE, "model.mjs"), "utf8").replace(/^export /gm, ""));
const CSS = readFileSync(join(HERE, "smr.css"), "utf8");
const stage = `<div class="smr-stage" tabindex="0" role="slider" aria-label="Steam methane reformer. Move across the figure, or use the left and right arrow keys, to change how hard the burners fire; move up and down, or use the up and down arrows, to change the steam-to-carbon ratio." aria-valuemin="${T_MIN}" aria-valuemax="${T_MAX}" aria-valuenow="870">${backSvg}<canvas class="smr-layer smr-gl" aria-hidden="true"></canvas>${frontSvg}</div>`;
const body = k.plateHtml({
  fig: "Fig 1",
  title: "Steam methane reformer",
  hint: "Across: firing · up: steam",
  readout: "870 °C · S/C 3.0",
  keys: [
    { mark: "lit", label: "Cut tube and handwheels: the catalyst bed, and the two valves you are turning" },
    { mark: "raised", label: "Bars on the analyzer, left to right: H₂, CO, CO₂ and CH₄ in the dry outlet gas" },
    { mark: "edge", label: "Dial: outlet temperature, 600 to 1000 °C" },
  ],
  caption:
    `CH₄ + H₂O ⇌ CO + 3H₂ takes 206 kJ per mole, so the tubes sit in a furnace: the flames heat the tube walls to about 900 °C and the nickel catalyst inside brings the gas close to equilibrium by the time it leaves the bottom. The shift CO + H₂O ⇌ CO₂ + H₂ runs alongside it. Every number here comes from that equilibrium at ${PRESSURE} bar (Xu and Froment's constants): firing harder raises the outlet temperature and burns down the methane slip; more steam pushes both reactions to the right, at the cost of more steam to raise. The boiler cools the gas to about 350 °C and raises that steam.`,
  body: `<style>${CSS}</style>${stage}`,
});
const name = THEME === "light" ? "smr.html" : "smr-dark.html";
const page = k.pageHtml({ title: "Steam methane reformer", theme: THEME, body, script: kitScript() + glScript() + live, width: 820 });
writeFileSync(join(HERE, name), page);
console.log("wrote", name, `${(page.length / 1024).toFixed(0)} KB`, `${R.items.length} items`);
A.auditOrExit(R, P, {});
