/** web/tests/tesseract.test.mjs - run with: node --test web/tests/tesseract.test.mjs */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import {
  CELLS, CELL_INDEX, MOVES, Tesseract, inverse, isMoved, parseMove, randomMoves, turnSticker,
} from '../js/engine.js';
import {
  CELL_DISTANCE, IDENTITY, SYMMETRY_COUNT, centreOn, compose, interpolate, moveInLayout, orient,
  planeRotation, slotsOf, stickerCorners, straighten, unfoldPoint,
} from '../js/geometry4d.js';

const key = (cube) => cube.stickers.map((s) => `${s.pos}|${s.normal}`).join(' ');
const near = (a, b, eps = 1e-9) => a.every((x, i) => Math.abs(x - b[i]) < eps);
const centre = (corners) => [0, 1, 2].map((i) => corners.reduce((sum, c) => sum + c[i], 0) / 8);
const still = { fold: 0, view: (v) => v, slots: CELLS.map((_, i) => i), turn: null, angle: 0, blend: 0, size: 1 };

test('the moves are the ones listed in rubik_constants.py', () => {
  const source = readFileSync(new URL('../../experiments/rubik_constants.py', import.meta.url), 'utf8');
  const line = source.split('\n').find((l) => l.startsWith('TESSERACT_CUBES_VALID_MOVES'));
  const [faces, axes] = [...line.matchAll(/\[("[^\]]*")\]/g)].map((m) => JSON.parse(`[${m[1]}]`));
  assert.deepEqual([...MOVES].sort(), faces.flatMap((f) => axes.map((a) => f + a)).sort());
});

test('216 different sticker places, still 216 after a scramble', () => {
  const cube = new Tesseract();
  const places = () => new Set(cube.stickers.map((s) => `${s.pos}|${s.normal}`));
  const solved = places();
  assert.equal(solved.size, 216);
  randomMoves(200).forEach((m) => cube.apply(m));
  assert.deepEqual([...places()].sort(), [...solved].sort());
});

test('every move carries 81 stickers, has order 4 and is undone by its inverse', () => {
  for (const move of MOVES) {
    const cube = new Tesseract();
    const start = key(cube);
    assert.equal(cube.stickers.filter((s) => isMoved(s, parseMove(move))).length, 81);
    for (let i = 1; i <= 4; i++) {
      cube.apply(move);
      assert.equal(key(cube) === start, i === 4, `${move} x${i}`);
      assert.equal(cube.isSolved(), i === 4);
    }
    cube.apply(move);
    cube.apply(inverse(move));
    assert.equal(key(cube), start);
  }
});

test('opposite cells commute, a scramble rewinds to solved', () => {
  const run = (...moves) => { const c = new Tesseract(); moves.forEach((m) => c.apply(m)); return key(c); };
  assert.equal(run('UX', 'DZ'), run('DZ', 'UX'));
  assert.notEqual(run('UX', 'RZ'), run('RZ', 'UX'));
  const cube = new Tesseract();
  const moves = randomMoves(100);
  moves.forEach((m) => cube.apply(m));
  assert.equal(cube.isSolved(), false);
  moves.reverse().forEach((m) => cube.apply(inverse(m)));
  assert.equal(cube.isSolved(), true);
});

test('unfolded, all cells lie flat and form the net drawn in cubi.jpg', () => {
  const at = { U: [0, 0, 0], R: [2, 0, 0], L: [-2, 0, 0], B: [0, 2, 0], F: [0, -2, 0], A: [0, 0, 2], K: [0, 0, -2], D: [0, 0, -4] };
  CELLS.forEach((cell, i) => {
    const p = [0, 0, 0, 0];
    p[cell.axis] = cell.sign * CELL_DISTANCE;
    assert.ok(near(unfoldPoint(p, i, 0), [...at[cell.id], 1].map((x) => x * CELL_DISTANCE)), cell.id);
    assert.ok(near(unfoldPoint(p, i, 1), p), `${cell.id} closed`);
  });
});

test('in the net a cell turns clockwise about the named axis', () => {
  // Seen from +X, clockwise takes +Z to +Y; the other axes follow cyclically.
  for (const cell of CELLS) {
    const middle = centre(stickerCorners(new Tesseract().stickers.find(
      (s) => s.cell === CELL_INDEX[cell.id] && s.pos.every((x, i) => x === s.normal[i])), still));
    ['X', 'Y', 'Z'].forEach((axis, k) => {
      const turn = parseMove(cell.id + axis);
      for (const s of new Tesseract().stickers.filter((q) => q.cell === turn.cellIndex)) {
        const before = centre(stickerCorners(s, still)).map((x, i) => x - middle[i]);
        const after = centre(stickerCorners(turnSticker(s, turn), still)).map((x, i) => x - middle[i]);
        const want = [];
        want[k] = before[k];
        want[(k + 1) % 3] = before[(k + 2) % 3];
        want[(k + 2) % 3] = -before[(k + 1) % 3];
        assert.ok(near(after, want), `${cell.id}${axis}`);
      }
    });
  }
});

test('the end of a move animation is the next still state', () => {
  const cube = new Tesseract();
  randomMoves(20).forEach((m) => cube.apply(m));
  for (const fold of [0, 0.4, 1]) {
    for (const move of MOVES) {
      const turn = parseMove(move);
      const frame = { ...still, fold };
      for (const s of cube.stickers) {
        const end = stickerCorners(s, { ...frame, turn, angle: Math.PI / 2, blend: 1 });
        const next = stickerCorners(turnSticker(s, turn), frame);
        assert.ok(end.every((c) => next.some((d) => near(c, d, 1e-7))), `${move} at fold ${fold}`);
      }
    }
  }
});

test('4D orientations: plane rotation, centring on a cell, interpolation', () => {
  assert.ok(near(orient(planeRotation([1, 0, 0, 0], [0, 0, 0, 1], 0.3), [1, 0, 0, 0]), [Math.cos(0.3), 0, 0, Math.sin(0.3)]));
  assert.ok(near(orient(planeRotation([1, 0, 0, 0], [0, 0, 0, 1], 0.3), [0, 1, 0, 0]), [0, 1, 0, 0]));
  let o = IDENTITY;
  for (const cell of [...CELLS, ...CELLS].map((_, i) => (i * 3) % 8)) {
    const next = centreOn(o, cell);
    const normal = [0, 0, 0, 0];
    normal[CELLS[cell].axis] = CELLS[cell].sign;
    assert.ok(near(orient(next, normal), [0, 0, 0, 1], 1e-6), CELLS[cell].id);
    assert.ok(near(orient(interpolate(o, next, 1), normal), [0, 0, 0, 1], 1e-6));
    o = next;
  }
});

test('any cell can be the centre of the net, and X, Y, Z follow the net on screen', () => {
  assert.equal(SYMMETRY_COUNT, 192);
  for (const move of MOVES) assert.equal(moveInLayout(IDENTITY, CELL_INDEX[move[0]], move[1], move.length > 2), move);
  let o = IDENTITY;
  for (const cellIndex of [5, 1, 2, 7, 0, 4, 6, 3]) {
    o = straighten(centreOn(o, cellIndex));
    const slots = slotsOf(o);
    assert.equal(slots[cellIndex], CELL_INDEX.U);
    assert.equal(new Set(slots).size, 8);
    const tilt = compose(planeRotation([0, 0, 0, 1], [0.6, 0, 0.8, 0], 0.3), o);
    assert.deepEqual(slotsOf(straighten(tilt)), slots);
    const frame = { ...still, view: (v) => orient(o, v), slots };
    const where = (cube) => cube.stickers.map((s) => [s, centre(stickerCorners(s, frame))]);
    const [, middle] = where(new Tesseract()).find(([s]) => s.cell === cellIndex && s.pos.every((x, i) => x === s.normal[i]));
    assert.ok(near(middle, [0, 0, 0], 1e-9), 'centred cell is in the middle');
    CELLS.forEach((cell, c) => ['X', 'Y', 'Z'].forEach((axis, k) => {
      const turn = parseMove(moveInLayout(o, c, axis, false));
      const own = where(new Tesseract()).filter(([s]) => s.cell === c);
      const [, hub] = own.find(([s]) => s.pos.every((x, i) => x === s.normal[i]));
      for (const [s, p] of own) {
        const before = p.map((x, i) => x - hub[i]);
        const after = centre(stickerCorners(turnSticker(s, turn), frame)).map((x, i) => x - hub[i]);
        const want = [];
        want[k] = before[k];
        want[(k + 1) % 3] = before[(k + 2) % 3];
        want[(k + 2) % 3] = -before[(k + 1) % 3];
        assert.ok(near(after, want, 1e-9), `${cell.id}${axis}`);
      }
    }));
  }
});
