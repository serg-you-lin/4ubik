/** web/js/app.js - controls, keyboard, history. */
import { CELLS, CELL_INDEX, Tesseract, inverse, parseMove, randomMoves } from './engine.js';
import { IDENTITY, moveInLayout, straighten } from './geometry4d.js';
import { Scene } from './scene.js';
import { paintTitle, paintWin } from './skin.js';

const STORAGE_KEY = '4ubik';
const $ = (id) => document.getElementById(id);

const cube = new Tesseract();
/** Every requested move since the solved state, `scrambled` of them random. */
let history = [];
let scrambled = 0;
let layout = IDENTITY;

function load() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY));
    if (!saved) return;
    saved.history.forEach((move) => cube.apply(move));
    history = saved.history;
    scrambled = saved.scrambled;
    if (saved.layout) layout = straighten(saved.layout);
  } catch {
    cube.reset();
  }
}

function save() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({ history, scrambled, layout: scene.base }));
  } catch { /* storage blocked: the game still works, it is just not kept */ }
}

load();
const scene = new Scene($('stage'), cube);
scene.base = layout;
scene.orientation = layout;

function refresh() {
  const { folded } = scene;
  const count = Math.max(0, history.length - scrambled);
  $('moves').textContent = `${count} ${count === 1 ? 'move' : 'moves'}`;
  $('undo').disabled = history.length === 0;
  $('rewind').disabled = history.length === 0;
  $('net').setAttribute('aria-pressed', String(!folded));
  $('hypercube').setAttribute('aria-pressed', String(folded));
  $('drift').disabled = !folded;
  $('drift').setAttribute('aria-pressed', String(scene.drift));
  $('hint').textContent = folded
    ? 'Drag to orbit. Shift-drag to turn in 4D. Double-click a cell to bring it to the centre.'
    : 'Drag to orbit. Click a cell to select it, then turn it about X, Y or Z. Double-click to centre it.';
  save();
}

function select(cellIndex) {
  scene.selected = cellIndex;
  const cell = CELLS[cellIndex];
  $('selected').textContent = cell.name;
  document.documentElement.style.setProperty('--cell', cell.id === 'K' ? '#7d8596' : cell.color);
  document.querySelectorAll('[data-cell]').forEach((button) =>
    button.setAttribute('aria-pressed', String(Number(button.dataset.cell) === cellIndex)));
}

function turn(axis, prime) {
  const move = moveInLayout(scene.base, scene.selected, axis, prime);
  history.push(move);
  // Keep up with fast typing.
  scene.play([move], scene.queue.length > 1 ? 260 : 620);
  refresh();
}

function undo() {
  if (!history.length) return;
  scene.play([inverse(history.pop())], 420);
  scrambled = Math.min(scrambled, history.length);
  refresh();
}

function rewind() {
  const moves = history.reverse().map(inverse);
  history = [];
  scrambled = 0;
  scene.play(moves, Math.max(90, Math.min(300, 6000 / moves.length)));
  refresh();
}

function scramble() {
  $('win').hidden = true;
  const moves = randomMoves(Number($('depth').value));
  history.push(...moves);
  scrambled = history.length;
  scene.play(moves, 170);
  refresh();
}

function setFolded(value) {
  if (value === scene.folded) return;
  scene.setFolded(value);
  refresh();
}

function centre(cellIndex) {
  scene.centre(cellIndex);
  refresh();
}

function resetView() {
  scene.straightenUp();
  scene.setBase(IDENTITY);
  refresh();
}

function showWin(count) {
  $('win-text').textContent = `Four dimensions, ${count} ${count === 1 ? 'move' : 'moves'}.`;
  $('win').hidden = false;
  // The next game starts from here.
  history = [];
  scrambled = 0;
  refresh();
}

let wasSolved = cube.isSolved();
scene.onCommit = () => {
  const solved = cube.isSolved();
  if (solved && !wasSolved && !scene.queue.length) {
    scene.celebrate();
    const own = history.length - scrambled;
    // Undo and rewind also end solved, but they are not a win.
    if (scrambled && own > 0) showWin(own);
  }
  wasSolved = solved;
  $('state').textContent = solved ? 'Solved' : 'Unsolved';
};
$('state').textContent = wasSolved ? 'Solved' : 'Unsolved';

// --- buttons ----------------------------------------------------------------

CELLS.forEach((cell, i) => {
  const button = document.createElement('button');
  button.type = 'button';
  button.dataset.cell = i;
  button.title = `${cell.name} (${cell.id})`;
  button.setAttribute('aria-label', cell.name);
  button.style.setProperty('--chip', cell.color);
  button.textContent = cell.id;
  button.addEventListener('click', () => select(i));
  $('cells').append(button);
});

document.querySelectorAll('[data-turn]').forEach((button) => {
  const axis = button.dataset.turn[0];
  const prime = button.dataset.turn.length > 1;
  const preview = () => { scene.previewTurn = parseMove(moveInLayout(scene.base, scene.selected, axis, false)); };
  const clear = () => { scene.previewTurn = null; };
  button.addEventListener('click', () => turn(axis, prime));
  button.addEventListener('pointerenter', preview);
  button.addEventListener('pointerleave', clear);
  button.addEventListener('focus', () => { if (button.matches(':focus-visible')) preview(); });
  button.addEventListener('blur', clear);
});

$('win-again').addEventListener('click', scramble);
$('win-close').addEventListener('click', () => { $('win').hidden = true; });
$('undo').addEventListener('click', undo);
$('rewind').addEventListener('click', rewind);
$('scramble').addEventListener('click', scramble);
$('net').addEventListener('click', () => setFolded(false));
$('hypercube').addEventListener('click', () => setFolded(true));
$('reset-view').addEventListener('click', resetView);
$('centre').addEventListener('click', () => centre(scene.selected));
$('drift').addEventListener('click', () => {
  if (scene.drift) scene.straightenUp();
  else scene.drift = true;
  refresh();
});

// --- keyboard ---------------------------------------------------------------

addEventListener('keydown', (event) => {
  if (event.target.matches('select, input') || event.altKey) return;
  const key = event.key.toUpperCase();
  if (event.ctrlKey || event.metaKey) {
    if (key !== 'Z') return;
    undo();
  } else if (key in CELL_INDEX) select(CELL_INDEX[key]);
  else if ('XYZ'.includes(key)) turn(key, event.shiftKey);
  else if (key === ' ' && !event.target.matches('button')) setFolded(!scene.folded);
  else return;
  event.preventDefault();
});

// --- pointer on the stage ---------------------------------------------------

const stage = $('stage');
let press = null;

addEventListener('pointerdown', (event) => {
  if (event.target !== stage) return;
  const in4d = scene.folded && (event.shiftKey || event.button === 2);
  press = { x: event.clientX, y: event.clientY, startX: event.clientX, startY: event.clientY, in4d };
  scene.controls.enabled = !in4d;
}, { capture: true });

addEventListener('pointermove', (event) => {
  if (!press?.in4d) return;
  scene.drag4d((event.clientX - press.x) * 0.007, (event.clientY - press.y) * 0.007);
  press.x = event.clientX;
  press.y = event.clientY;
});

addEventListener('pointerup', (event) => {
  scene.controls.enabled = true;
  if (press?.in4d && !scene.busy) {
    scene.settleBase();
    save();
  }
  const click = press && Math.hypot(event.clientX - press.startX, event.clientY - press.startY) < 5;
  press = null;
  if (!click || event.target !== stage) return;
  const sticker = scene.pick(event);
  if (sticker) select(sticker.cell);
});

addEventListener('pointercancel', () => {
  press = null;
  scene.controls.enabled = true;
});

stage.addEventListener('dblclick', (event) => {
  const sticker = scene.pick(event);
  if (sticker) centre(sticker.cell);
});
stage.addEventListener('contextmenu', (event) => event.preventDefault());

paintTitle(document.querySelector('h1'));
paintWin($('win'), scene.calm);
select(0);
refresh();

/** For the console and the browser check. */
window.rubik = { cube, scene };
