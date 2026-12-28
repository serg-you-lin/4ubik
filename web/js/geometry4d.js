/**
 * web/js/geometry4d.js - from 4D stickers to 3D points. Pure functions.
 *
 * The net and the hypercube are one object: each cell is hinged on its
 * neighbour and turns by 90 degrees in 4D. Flat, all cells lie in the same 3D
 * space (the net); closed, they bound the hypercube.
 */
import { CELLS, MOVES, cellOf, dot, isMoved, parseMove, rotateInPlane, turnSticker } from './engine.js';

/** Distance of a cell from the 4D centre, sticker pitch, sticker half size. */
export const CELL_DISTANCE = 1.22;
export const PITCH = 0.6;
export const HALF_STICKER = 0.245;
/** Distance of the 4D eye. It looks along +w, so Up is the far cell. */
export const EYE = 3.3;

export const clamp01 = (x) => Math.min(1, Math.max(0, x));
export const smoothstep = (a, b, x) => {
  const t = clamp01((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};

/** Down closes first, then the side cells one after the other. */
const FOLD_WINDOW = CELLS.map((cell, i) => {
  if (cell.id === 'U') return null;
  if (cell.id === 'D') return [0, 0.55];
  const start = 0.18 + (i - 2) * 0.05;
  return [start, start + 0.57];
});

/** Hinge angle still open for a cell: PI/2 flat, 0 closed. */
export function openAngle(cellIndex, fold) {
  const range = FOLD_WINDOW[cellIndex];
  return range ? (Math.PI / 2) * (1 - smoothstep(range[0], range[1], fold)) : 0;
}

function swing(p, axis, sign, hingeW, angle) {
  const u = p[axis] * sign - CELL_DISTANCE;
  const v = p[3] - hingeW;
  const c = Math.cos(angle);
  const s = Math.sin(angle);
  const out = [...p];
  out[axis] = (u * c - v * s + CELL_DISTANCE) * sign;
  out[3] = u * s + v * c + hingeW;
  return out;
}

const KATA = CELLS.findIndex((cell) => cell.id === 'K');

/** Move a point of the closed hypercube to where its place in the net is at this fold. */
export function unfoldPoint(p, cellIndex, fold) {
  const { axis, sign } = CELLS[cellIndex];
  if (axis < 3) return swing(p, axis, sign, CELL_DISTANCE, openAngle(cellIndex, fold));
  if (sign > 0) return p;
  const onKata = swing(p, 2, -1, -CELL_DISTANCE, openAngle(cellIndex, fold));
  return swing(onKata, 2, -1, CELL_DISTANCE, openAngle(KATA, fold));
}

/** 4D perspective. The scale is 1 on the flat net at every fold value 0. */
export function project(p, fold) {
  const eye = EYE + 2.6 * Math.sin(Math.PI * clamp01(fold));
  const flatScale = 1 + (1 - fold) * (CELL_DISTANCE / eye);
  const k = (eye * flatScale) / Math.max(0.45, eye + p[3]);
  return [p[0] * k, p[1] * k, p[2] * k];
}

const CORNERS = Array.from({ length: 8 }, (_, i) => [i & 1 ? 1 : -1, i & 2 ? 1 : -1, i & 4 ? 1 : -1]);

/**
 * The 8 corners of a sticker in 3D.
 *
 * frame.fold   0 = net, 1 = hypercube
 * frame.view   function applied to 4D points (the 4D camera)
 * frame.slots  place in the net of each cell (see slotsOf)
 * frame.turn   parsed move under way, or null
 * frame.angle  how far that move has gone, in radians
 * frame.blend  0..1, passage of a sticker from its old cell to its new one
 * frame.size   sticker size factor
 */
export function stickerCorners(sticker, frame) {
  const { fold, view, slots, turn, angle, blend, size } = frame;
  const moving = turn && isMoved(sticker, turn);
  const spin = moving ? (v) => rotateInPlane(v, turn.from, turn.to, angle) : (v) => v;
  const target = moving ? turnSticker(sticker, turn).cell : sticker.cell;

  // The cell that faces the 4D eye would swallow the others: shrink it away.
  const facing = -view(spin(sticker.normal))[3];
  const half = HALF_STICKER * size * (1 - fold * smoothstep(0.45, 0.8, facing));

  const free = [0, 1, 2, 3].filter((axis) => sticker.normal[axis] === 0);
  return CORNERS.map((corner) => {
    const rest = sticker.pos.map((x, i) => (sticker.normal[i] ? x * CELL_DISTANCE : x * PITCH));
    free.forEach((axis, i) => { rest[axis] += corner[i] * half; });
    const p = spin(rest);
    const place = (cell) => project(unfoldPoint(view(p), slots[cell], fold), fold);
    const a = place(sticker.cell);
    if (target === sticker.cell || blend <= 0) return a;
    const b = place(target);
    return a.map((x, i) => x + (b[i] - x) * blend);
  });
}

// --- 4D orientation as a pair of unit quaternions: v -> left * v * right ---

const mul = (a, b) => [
  a[0] * b[3] + a[3] * b[0] + a[1] * b[2] - a[2] * b[1],
  a[1] * b[3] + a[3] * b[1] + a[2] * b[0] - a[0] * b[2],
  a[2] * b[3] + a[3] * b[2] + a[0] * b[1] - a[1] * b[0],
  a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2],
];
const conj = (q) => [-q[0], -q[1], -q[2], q[3]];
const normalize = (q) => {
  const n = Math.sqrt(dot(q, q));
  return q.map((x) => x / n);
};

export const IDENTITY = { left: [0, 0, 0, 1], right: [0, 0, 0, 1] };

export const orient = (o, v) => mul(mul(o.left, v), o.right);

/** `first`, then `second`. */
export const compose = (second, first) => ({
  left: normalize(mul(second.left, first.left)),
  right: normalize(mul(first.right, second.right)),
});

/** Rotation by `angle` in the plane from unit vector `from` to `to`. */
export function planeRotation(from, to, angle) {
  const half = rotateInPlane(from, from, to, angle / 2);
  return { left: mul(half, conj(from)), right: mul(conj(from), half) };
}

function slerp(a, b, t) {
  const c = Math.min(1, Math.max(-1, dot(a, b)));
  const angle = Math.acos(c);
  if (Math.sin(angle) < 1e-5) return t < 0.5 ? a : b;
  return normalize(a.map((x, i) =>
    (x * Math.sin((1 - t) * angle) + b[i] * Math.sin(t * angle)) / Math.sin(angle)));
}

export function interpolate(a, b, t) {
  const flip = dot(a.left, b.left) + dot(a.right, b.right) < 0 ? -1 : 1;
  const signed = (q) => q.map((x) => x * flip);
  return { left: slerp(a.left, signed(b.left), t), right: slerp(a.right, signed(b.right), t) };
}

/** The orientation nearest to `o` that brings a cell to the centre (+w). */
export function centreOn(o, cellIndex) {
  const { axis, sign } = CELLS[cellIndex];
  const now = orient(o, [0, 1, 2, 3].map((i) => (i === axis ? sign : 0)));
  const w = Math.min(1, Math.max(-1, now[3]));
  if (w > 0.99999) return o;
  // Opposite cell: any plane through w works, take x.
  let side = [now[0], now[1], now[2], 0];
  side = Math.hypot(...side) < 1e-4 ? [1, 0, 0, 0] : normalize(side);
  return compose(planeRotation(side, [0, 0, 0, 1], Math.PI / 2 - Math.asin(w)), o);
}

const BASIS = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]];
const rounded = (v) => v.map((x) => Math.round(x) + 0);
const normalOf = ({ axis, sign }) => BASIS[axis].map((x) => x * sign);

/** The 192 rotations that carry the hypercube onto itself. */
const SYMMETRIES = (() => {
  const steps = BASIS.flatMap((a, i) => BASIS.flatMap((b, j) => (i === j ? [] : [planeRotation(a, b, Math.PI / 2)])));
  const found = new Map();
  const visit = [IDENTITY];
  while (visit.length) {
    const o = visit.pop();
    const axes = BASIS.map((v) => rounded(orient(o, v)));
    if (found.has(String(axes))) continue;
    found.set(String(axes), { o, axes });
    steps.forEach((step) => visit.push(compose(step, o)));
  }
  return [...found.values()];
})();

export const SYMMETRY_COUNT = SYMMETRIES.length;

/** The nearest orientation in which the hypercube is straight. */
export function straighten(o) {
  const now = BASIS.map((v) => orient(o, v));
  const closeness = ({ axes }) => axes.reduce((sum, v, i) => sum + dot(v, now[i]), 0);
  return SYMMETRIES.reduce((best, s) => (closeness(s) > closeness(best) ? s : best)).o;
}

/** Which place of the net each cell takes, for a straight orientation. */
export const slotsOf = (o) => CELLS.map((cell) => cellOf(rounded(orient(o, normalOf(cell)))));

/**
 * The move that turns a cell about X, Y or Z of the net as it is laid out in a
 * straight orientation. In the starting layout it is just cell + axis.
 */
export function moveInLayout(o, cellIndex, axis, prime) {
  const shown = parseMove(CELLS[slotsOf(o)[cellIndex]].id + axis + (prime ? "'" : ''));
  const back = { left: conj(o.left), right: conj(o.right) };
  const from = rounded(orient(back, shown.from));
  const to = rounded(orient(back, shown.to));
  return MOVES.find((move) => {
    const turn = parseMove(move);
    const end = (v) => rounded(rotateInPlane(v, turn.from, turn.to, Math.PI / 2));
    return turn.cellIndex === cellIndex && dot(end(from), to) === 1 && dot(end(to), from) === -1;
  });
}
