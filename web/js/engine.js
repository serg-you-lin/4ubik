/**
 * web/js/engine.js - the 3x3x3x3 puzzle, without any graphics.
 *
 * The tesseract has 8 cubic cells. Each cell shows 27 stickers, 216 in all.
 * A sticker is a 4D position (the piece it belongs to, coordinates -1/0/1) and
 * a 4D normal (the cell it is on). A move turns one outer layer by 90 degrees,
 * so both vectors go through the same integer 4x4 matrix.
 *
 * 4D axes: 0 = Left/Right, 1 = Front/Back, 2 = Kata/Ana, 3 = Down/Up.
 */

export const CELLS = [
  { id: 'U', name: 'Up', axis: 3, sign: 1, color: '#d9dde6' },
  { id: 'D', name: 'Down', axis: 3, sign: -1, color: '#ffd400' },
  { id: 'F', name: 'Front', axis: 1, sign: -1, color: '#12b84a' },
  { id: 'B', name: 'Back', axis: 1, sign: 1, color: '#1c5cff' },
  { id: 'L', name: 'Left', axis: 0, sign: -1, color: '#ff7a00' },
  { id: 'R', name: 'Right', axis: 0, sign: 1, color: '#e8112d' },
  { id: 'A', name: 'Ana', axis: 2, sign: 1, color: '#a42bff' },
  { id: 'K', name: 'Kata', axis: 2, sign: -1, color: '#2b303c' },
];

export const CELL_INDEX = Object.fromEntries(CELLS.map((cell, i) => [cell.id, i]));

/** Every move: cell letter + axis of the unfolded net + optional prime. */
export const MOVES = CELLS.flatMap((cell) =>
  ['X', 'Y', 'Z'].flatMap((axis) => [`${cell.id}${axis}`, `${cell.id}${axis}'`]));

const unit = (axis, sign = 1) => [0, 1, 2, 3].map((i) => (i === axis ? sign : 0));

/**
 * The 4D directions that point along net X, Y and Z inside a cell.
 * Up is the centre of the net. A side cell is hinged on Up, so the direction
 * that leaves Up is -w there; Down hangs below Kata and continues it.
 */
export function netAxes(cell) {
  const axes = [unit(0), unit(1), unit(2)];
  if (cell.axis < 3) axes[cell.axis] = unit(3, -cell.sign);
  else if (cell.sign < 0) axes[2] = unit(2, -1);
  return axes;
}

/**
 * Split a move into its layer and its turn.
 * The turn goes from direction `from` to direction `to`; without the prime it
 * is clockwise seen from the positive end of the net axis.
 */
export function parseMove(move) {
  const match = /^([UDFBLRAK])([XYZ])('?)$/.exec(move);
  if (!match) throw new Error(`Unknown move: ${move}`);
  const cellIndex = CELL_INDEX[match[1]];
  const cell = CELLS[cellIndex];
  const axes = netAxes(cell);
  const k = 'XYZ'.indexOf(match[2]);
  let from = axes[(k + 2) % 3];
  let to = axes[(k + 1) % 3];
  if (match[3]) [from, to] = [to, from];
  return { cellIndex, cell, from, to };
}

export const inverse = (move) => (move.endsWith("'") ? move.slice(0, -1) : `${move}'`);

export const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3];

/** Rotate `v` by `angle` in the plane from `from` to `to` (unit, orthogonal). */
export function rotateInPlane(v, from, to, angle) {
  const a = dot(v, from);
  const b = dot(v, to);
  const c = Math.cos(angle) - 1;
  const s = Math.sin(angle);
  return v.map((x, i) => x + from[i] * (a * c - b * s) + to[i] * (a * s + b * c));
}

const quarterTurn = (v, from, to) => rotateInPlane(v, from, to, Math.PI / 2).map((x) => Math.round(x) + 0);

export function cellOf(normal) {
  const axis = normal.findIndex((x) => x !== 0);
  return CELLS.findIndex((cell) => cell.axis === axis && cell.sign === normal[axis]);
}

/** Does this move carry the sticker with it? */
export const isMoved = (sticker, turn) => sticker.pos[turn.cell.axis] === turn.cell.sign;

export function turnSticker(sticker, turn) {
  if (!isMoved(sticker, turn)) return sticker;
  const normal = quarterTurn(sticker.normal, turn.from, turn.to);
  return { ...sticker, pos: quarterTurn(sticker.pos, turn.from, turn.to), normal, cell: cellOf(normal) };
}

export class Tesseract {
  constructor() {
    this.reset();
  }

  reset() {
    this.stickers = CELLS.flatMap((cell, home) => {
      const normal = unit(cell.axis, cell.sign);
      const free = [0, 1, 2, 3].filter((axis) => axis !== cell.axis);
      return Array.from({ length: 27 }, (_, n) => {
        const pos = [...normal];
        [n % 3, Math.floor(n / 3) % 3, Math.floor(n / 9)].forEach((v, i) => { pos[free[i]] = v - 1; });
        return { home, cell: home, pos, normal };
      });
    });
  }

  apply(move) {
    const turn = parseMove(move);
    this.stickers = this.stickers.map((sticker) => turnSticker(sticker, turn));
  }

  /** Cell centres never leave their cell, so solved = every colour at home. */
  isSolved() {
    return this.stickers.every((sticker) => sticker.home === sticker.cell);
  }
}

/** Random moves; the same cell is never turned twice in a row. */
export function randomMoves(count, random = Math.random) {
  const moves = [];
  while (moves.length < count) {
    const move = MOVES[Math.floor(random() * MOVES.length)];
    if (moves.at(-1)?.[0] !== move[0]) moves.push(move);
  }
  return moves;
}
