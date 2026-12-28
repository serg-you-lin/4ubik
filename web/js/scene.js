/**
 * web/js/scene.js - draws the tesseract with Three.js and plays every transition.
 *
 * All 216 stickers live in one buffer that is recomputed from 4D at each frame
 * in which something moves.
 */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { CELLS, isMoved, parseMove } from './engine.js';
import {
  CELL_DISTANCE, IDENTITY, centreOn, clamp01, compose, interpolate, orient, planeRotation,
  slotsOf, smoothstep, stickerCorners, straighten,
} from './geometry4d.js';
import { Stars } from './stars.js';

/** Closed, a cell needs no place in the net: unfolding leaves it alone. */
const NO_SLOTS = CELLS.map((_, i) => i);

const STICKERS = 216;
const VERTICES = STICKERS * 24;
const SPARKS = 900;

/** The 6 faces of a sticker as indices into its 8 corners. */
const FACES = [[0, 2, 6, 4], [1, 5, 7, 3], [0, 4, 5, 1], [2, 3, 7, 6], [0, 1, 3, 2], [4, 6, 7, 5]];
const FACE_UV = [[-1, -1], [1, -1], [1, 1], [-1, 1]];

/** Wind up, whip through, overshoot, settle. */
function snap(t) {
  if (t < 0.16) return -0.045 * Math.sin((Math.PI * t) / 0.16);
  const u = (t - 0.16) / 0.84;
  return 1 - Math.exp(-7.5 * u) * Math.cos(8.2 * u) * (1 - u);
}
const easeInOut = (t) => (t < 0.5 ? 8 * t ** 4 : 1 - ((-2 * t + 2) ** 4) / 2);

/** z is up in the net, y is up in Three.js. */
const toWorld = ([x, y, z]) => [x, z, -y];

export class Scene {
  constructor(canvas, cube) {
    this.canvas = canvas;
    this.cube = cube;
    this.calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    this.queue = [];
    this.active = null;
    this.fold = 0;
    this.folded = false;
    this.orientation = IDENTITY;
    /** Straight orientation that sets the layout of the net. */
    this.base = IDENTITY;
    this.rush = 0;
    this.drift = false;
    this.wave = null;
    this.selected = 0;
    this.previewTurn = null;
    this.glow = new Float32Array(STICKERS);
    this.heat = new Float32Array(STICKERS);
    this.kick = 0;
    this.dirty = true;
    this.onCommit = () => {};

    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.renderer.toneMapping = THREE.NeutralToneMapping;
    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color('#04050a');
    const pmrem = new THREE.PMREMGenerator(this.renderer);
    this.scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    this.scene.environmentIntensity = 0.4;
    const key = new THREE.DirectionalLight('#ffffff', 1.5);
    key.position.set(5, 9, 7);
    this.scene.add(key);

    this.camera = new THREE.PerspectiveCamera(38, 1, 0.1, 1000);
    this.camera.position.set(8.4, 5.4, 11.2);
    this.controls = new OrbitControls(this.camera, canvas);
    this.controls.enableDamping = true;
    this.controls.enablePan = false;
    this.controls.minDistance = 5;
    this.controls.maxDistance = 30;

    this.stars = new Stars(this.renderer.getPixelRatio());
    this.scene.add(this.stars);
    this.group = new THREE.Group();
    this.scene.add(this.group);
    this.buildStickers();
    this.buildSparks();

    this.composer = new EffectComposer(this.renderer);
    this.composer.renderTarget1.samples = 4;
    this.composer.renderTarget2.samples = 4;
    this.composer.addPass(new RenderPass(this.scene, this.camera));
    this.bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), 0.2, 0.45, 0.9);
    this.composer.addPass(this.bloom);
    this.composer.addPass(new OutputPass());

    addEventListener('resize', () => this.resize());
    // The help text changes the height of the controls.
    new ResizeObserver(() => this.resize()).observe(document.querySelector('.dock'));
    this.resize();
    this.last = performance.now();
    this.renderer.setAnimationLoop((now) => this.frame(now));
  }

  buildStickers() {
    const geometry = new THREE.BufferGeometry();
    this.positions = new THREE.BufferAttribute(new Float32Array(VERTICES * 3), 3);
    this.colors = new THREE.BufferAttribute(new Float32Array(VERTICES * 3), 3);
    this.glows = new THREE.BufferAttribute(new Float32Array(VERTICES), 1);
    const uv = new Float32Array(VERTICES * 2);
    const index = [];
    for (let v = 0; v < VERTICES; v += 4) {
      index.push(v, v + 1, v + 2, v, v + 2, v + 3);
      FACE_UV.forEach((pair, i) => uv.set(pair, (v + i) * 2));
    }
    geometry.setIndex(index);
    geometry.setAttribute('position', this.positions);
    geometry.setAttribute('aTint', this.colors);
    geometry.setAttribute('aGlow', this.glows);
    geometry.setAttribute('aFace', new THREE.BufferAttribute(uv, 2));
    geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 100);

    const material = new THREE.MeshStandardMaterial({
      roughness: 0.32, metalness: 0.05, flatShading: true, side: THREE.DoubleSide,
    });
    material.onBeforeCompile = (shader) => {
      const varyings = 'varying vec3 vTint; varying float vGlow; varying vec2 vFace;';
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', `#include <common>
          attribute vec3 aTint; attribute float aGlow; attribute vec2 aFace; ${varyings}`)
        .replace('#include <begin_vertex>', `#include <begin_vertex>
          vTint = aTint; vGlow = aGlow; vFace = aFace;`);
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', `#include <common>\n${varyings}`)
        .replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb = vTint;')
        .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
          float rim = smoothstep(0.78, 0.98, max(abs(vFace.x), abs(vFace.y)));
          totalEmissiveRadiance += vTint * (0.04 + vGlow * 0.5);
          totalEmissiveRadiance += mix(vTint, vec3(0.8, 0.88, 1.0), 0.4) * rim * (0.16 + vGlow * 1.1);`);
    };
    this.mesh = new THREE.Mesh(geometry, material);
    this.mesh.frustumCulled = false;
    this.group.add(this.mesh);
    this.tints = CELLS.map((cell) => new THREE.Color(cell.color));
  }

  buildSparks() {
    const geometry = new THREE.BufferGeometry();
    this.sparkPositions = new THREE.BufferAttribute(new Float32Array(SPARKS * 3).fill(999), 3);
    this.sparkColors = new THREE.BufferAttribute(new Float32Array(SPARKS * 3), 3);
    geometry.setAttribute('position', this.sparkPositions);
    geometry.setAttribute('color', this.sparkColors);
    this.sparks = Array.from({ length: SPARKS }, () => ({ life: 0, velocity: [0, 0, 0], tint: null }));
    this.nextSpark = 0;
    this.sparksAlive = false;
    const points = new THREE.Points(geometry, new THREE.PointsMaterial({
      size: 0.055, vertexColors: true, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false,
    }));
    points.frustumCulled = false;
    this.group.add(points);
  }

  resize() {
    const { clientWidth: w, clientHeight: h } = this.canvas.parentElement;
    this.renderer.setSize(w, h, false);
    this.composer.setSize(w, h);
    this.camera.aspect = w / h;
    // Centre the tesseract in the free space, with the whole net in view.
    const dock = document.querySelector('.dock').offsetHeight;
    // On a phone the title is above the puzzle, elsewhere it is beside it.
    const narrow = matchMedia('(max-width: 720px)').matches;
    const top = narrow ? document.querySelector('header').getBoundingClientRect().bottom : 0;
    this.camera.setViewOffset(w, h, 0, (dock - top) / 2, w, h);
    this.camera.zoom = Math.min(1.02 * (1 - (dock + top) / h), (w / h) / 1.05);
    this.camera.updateProjectionMatrix();
  }

  // --- requests -------------------------------------------------------------

  /** Queue moves. `duration` is in milliseconds per move. */
  play(moves, duration = 620) {
    moves.forEach((move) => this.queue.push({ kind: 'move', move, duration: this.calm ? 120 : duration }));
  }

  setFolded(folded) {
    this.folded = folded;
    // Only a straight hypercube can open.
    if (!folded) this.straightenUp();
    this.queueFold(folded ? 1 : 0, 2300);
  }

  /** Bring a cell to the centre. The net stays a net, laid out around it. */
  centre(cellIndex) {
    this.straightenUp();
    this.setBase(centreOn(this.base, cellIndex));
  }

  /** Change the layout; the net closes, turns in 4D and opens again. */
  setBase(target) {
    this.base = straighten(target);
    if (!this.folded) this.queueFold(1, 1300);
    this.queueOrient(this.base);
    if (!this.folded) this.queueFold(0, 1300);
  }

  /** Stop the drift and settle on the nearest straight orientation. */
  straightenUp() {
    if (this.drift) this.settleBase();
    this.drift = false;
    this.queueOrient(this.base);
  }

  /** After a free 4D turn, the layout is the nearest one to what is on screen. */
  settleBase() {
    this.base = straighten(this.orientation);
  }

  queueFold(value, duration) {
    this.queue.push({ kind: 'fold', value, duration: this.calm ? 1 : duration });
  }

  queueOrient(target) {
    this.queue.push({ kind: 'orient', target, duration: this.calm ? 1 : 1100 });
  }

  /** Free 4D turn while dragging, only on the closed hypercube. */
  drag4d(dx, dy) {
    if (this.fold < 1 || this.active || this.queue.length) return false;
    const right = new THREE.Vector3().setFromMatrixColumn(this.camera.matrixWorld, 0);
    const up = new THREE.Vector3().setFromMatrixColumn(this.camera.matrixWorld, 1);
    const d = right.multiplyScalar(dx).add(up.multiplyScalar(-dy));
    const angle = d.length();
    if (angle < 1e-6) return true;
    this.orientation = compose(planeRotation([0, 0, 0, 1], [d.x / angle, -d.z / angle, d.y / angle, 0], angle), this.orientation);
    this.dirty = true;
    return true;
  }

  celebrate() {
    this.wave = { time: 0, origin: [0, 0, 0], strength: this.calm ? 0 : 0.5, life: 2.2 };
    this.heat.fill(1);
    this.cube.stickers.forEach((_, i) => this.emit(i, 3, 3.2));
  }

  /** Sticker under a pointer event, or null. */
  pick(event) {
    const box = this.canvas.getBoundingClientRect();
    const ray = new THREE.Raycaster();
    ray.setFromCamera(new THREE.Vector2(
      ((event.clientX - box.left) / box.width) * 2 - 1,
      1 - ((event.clientY - box.top) / box.height) * 2,
    ), this.camera);
    const hit = ray.intersectObject(this.mesh)[0];
    return hit ? this.cube.stickers[Math.floor(hit.faceIndex / 12)] : null;
  }

  get busy() {
    return Boolean(this.active || this.queue.length);
  }

  // --- animation ------------------------------------------------------------

  frame(now) {
    const dt = Math.min(0.05, Math.max(0, now - this.last) / 1000);
    this.last = now;
    this.advance(dt);
    this.updateStickers(dt);
    this.updateSparks(dt);
    const rushing = !this.calm && ['fold', 'orient'].includes(this.active?.kind) ? 1 : 0;
    this.rush += (rushing - this.rush) * (1 - Math.exp(-3 * dt));
    this.stars.advance(this.calm ? 0 : dt, this.rush);

    // Flat, the net hangs down from Up: slide it so that it stays centred.
    const f = easeInOut(this.fold);
    this.group.position.y = (1 - f) * CELL_DISTANCE;
    this.group.rotation.y = this.calm ? 0 : -0.9 * Math.sin(Math.PI * this.fold);
    this.group.scale.setScalar(1 + 0.6 * f);
    this.kick *= Math.exp(-7 * dt);
    this.camera.fov = 38 - 2.2 * this.kick;
    this.camera.updateProjectionMatrix();
    this.bloom.strength = 0.16 + 0.3 * this.kick;
    this.controls.update();
    this.composer.render();
  }

  advance(dt) {
    if (!this.active && this.queue.length) this.start(this.queue.shift());
    const job = this.active;
    if (!job) {
      if (this.drift && this.fold === 1) {
        this.orientation = compose(planeRotation([0, 0, 0, 1], [0.8, 0.6, 0, 0], dt * 0.35), this.orientation);
        this.dirty = true;
      }
      return;
    }
    job.time += (dt * 1000) / job.duration;
    const t = clamp01(job.time);
    if (job.kind === 'fold') this.fold = job.from + (job.value - job.from) * t;
    if (job.kind === 'orient') this.orientation = interpolate(job.from, job.target, easeInOut(t));
    this.dirty = true;
    if (t < 1) return;
    this.active = null;
    if (job.kind === 'orient') this.orientation = job.target;
    if (job.kind === 'move') this.finishMove(job);
    if (job.kind === 'fold' && job.value !== job.from) this.impact([0, 0, 0], 0.22, 1);
  }

  start(job) {
    job.time = 0;
    if (job.kind === 'move') job.turn = parseMove(job.move);
    if (job.kind === 'fold') job.from = this.fold;
    if (job.kind === 'orient') {
      job.from = this.orientation;
      const still = [...job.from.left, ...job.from.right];
      if ([...job.target.left, ...job.target.right].every((x, i) => Math.abs(x - still[i]) < 1e-9)) job.duration = 1;
    }
    this.active = job;
  }

  finishMove(job) {
    const moved = this.cube.stickers.map((s) => isMoved(s, job.turn));
    this.cube.apply(job.move);
    const slow = job.duration > 300;
    const origin = [0, 0, 0];
    let count = 0;
    moved.forEach((yes, i) => {
      if (!yes) return;
      this.heat[i] = Math.max(this.heat[i], slow ? 0.75 : 0.4);
      if (this.cube.stickers[i].cell === job.turn.cellIndex) {
        this.stickerCentre(i).forEach((x, k) => { origin[k] += x; });
        count += 1;
      }
      if (slow) this.emit(i, 2, 1.6);
    });
    this.impact(origin.map((x) => x / count), slow ? 0.16 : 0.05, slow ? 1 : 0.35);
    this.onCommit(job.move);
  }

  impact(origin, strength, kick) {
    if (this.calm) return;
    this.wave = { time: 0, origin, strength, life: 0.9 };
    this.kick = Math.max(this.kick, kick);
  }

  stickerCentre(i) {
    const p = this.positions.array;
    const a = i * 72;
    // Corners 0 and 7 are opposite: first vertex of face 0, third of face 1.
    return [0, 1, 2].map((k) => (p[a + k] + p[a + 18 + k]) / 2);
  }

  updateStickers(dt) {
    const wanted = this.active?.kind === 'move' ? this.active.turn : this.previewTurn;
    let changed = false;
    this.cube.stickers.forEach((s, i) => {
      this.heat[i] *= Math.exp(-3.2 * dt);
      const base = wanted && isMoved(s, wanted) ? 0.42 : s.cell === this.selected ? 0.16 : 0;
      const goal = base + this.heat[i];
      const next = this.glow[i] + (goal - this.glow[i]) * (1 - Math.exp(-14 * dt));
      if (Math.abs(next - this.glow[i]) > 1e-4) {
        this.glow[i] = next;
        this.glows.array.fill(next, i * 24, i * 24 + 24);
        changed = true;
      }
    });
    if (changed) this.glows.needsUpdate = true;
    if (this.wave && (this.wave.time += dt) > this.wave.life) {
      this.wave = null;
      this.dirty = true;
    }
    if (!this.dirty && !this.wave) return;
    this.dirty = false;

    const job = this.active?.kind === 'move' ? this.active : null;
    const t = job ? clamp01(job.time) : 0;
    const progress = job && (this.calm ? easeInOut(t) : snap(t));
    const frame = {
      fold: this.fold,
      view: (v) => orient(this.orientation, v),
      slots: this.fold < 1 ? slotsOf(this.orientation) : NO_SLOTS,
      turn: job?.turn ?? null,
      angle: job ? (progress * Math.PI) / 2 : 0,
      blend: job ? smoothstep(0, 1, progress) : 0,
      // Smaller when closed, so that the inner cell shows through the gaps.
      size: 1 - 0.3 * easeInOut(this.fold) - 0.12 * Math.sin(Math.PI * this.fold),
    };
    const flight = job && !this.calm ? Math.sin(Math.PI * clamp01(progress)) : 0;
    this.cube.stickers.forEach((s, i) => this.writeSticker(s, i, frame, flight));
    this.positions.needsUpdate = true;
    this.colors.needsUpdate = true;
  }

  writeSticker(sticker, i, frame, flight) {
    const corners = stickerCorners(sticker, frame).map(toWorld);
    const middle = [0, 1, 2].map((k) => (corners[0][k] + corners[7][k]) / 2);
    const push = [0, 0, 0];
    // Flat, the stickers that change cell jump clear of the others.
    if (flight && isMoved(sticker, frame.turn) && sticker.cell !== frame.turn.cellIndex) {
      const lift = 0.35 * flight * (1 - this.fold);
      middle.forEach((x, k) => { push[k] += x * lift; });
    }
    if (this.wave) {
      const { origin, time, strength, life } = this.wave;
      const away = middle.map((x, k) => x - origin[k]);
      const distance = Math.hypot(...away) || 1;
      const phase = time * 7 - distance;
      const ring = Math.exp(-(phase * phase) * 1.4) * strength * (1 - time / life);
      away.forEach((x, k) => { push[k] += (x / distance) * ring; });
    }
    const p = this.positions.array;
    const c = this.colors.array;
    const tint = this.tints[sticker.home];
    let v = i * 72;
    for (const face of FACES) {
      for (const corner of face) {
        for (let k = 0; k < 3; k++) p[v + k] = corners[corner][k] + push[k];
        c[v] = tint.r; c[v + 1] = tint.g; c[v + 2] = tint.b;
        v += 3;
      }
    }
  }

  emit(i, amount, speed) {
    if (this.calm) return;
    const from = this.stickerCentre(i);
    const tint = this.tints[this.cube.stickers[i].home];
    for (let n = 0; n < amount; n++) {
      const slot = this.nextSpark++ % SPARKS;
      const away = from.map((x) => x * 0.35 + (Math.random() - 0.5) * 2);
      const length = Math.hypot(...away) || 1;
      this.sparks[slot] = {
        life: 0.5 + Math.random() * 0.6,
        velocity: away.map((x) => (x / length) * speed * (0.4 + Math.random())),
        tint,
      };
      this.sparkPositions.array.set(from, slot * 3);
    }
    this.sparksAlive = true;
  }

  updateSparks(dt) {
    if (!this.sparksAlive) return;
    this.sparksAlive = false;
    const drag = Math.exp(-2.4 * dt);
    this.sparks.forEach((spark, i) => {
      if (spark.life <= 0) return;
      spark.life -= dt;
      this.sparksAlive = true;
      const alive = spark.life > 0;
      const fade = clamp01(spark.life * 1.8);
      ['r', 'g', 'b'].forEach((channel, k) => {
        spark.velocity[k] *= drag;
        const at = i * 3 + k;
        this.sparkPositions.array[at] = alive ? this.sparkPositions.array[at] + spark.velocity[k] * dt : 999;
        this.sparkColors.array[at] = (spark.tint[channel] + 0.08) * fade;
      });
    });
    this.sparkPositions.needsUpdate = true;
    this.sparkColors.needsUpdate = true;
  }
}
