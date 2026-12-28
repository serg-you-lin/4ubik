/**
 * web/js/stars.js - a 3D star map around the tesseract.
 *
 * Stars have real positions at different depths, so orbiting and zooming move
 * the near ones against the far ones. A tilted band forms a galaxy.
 */
import * as THREE from 'three';

const FIELD = 9000;
const BAND = 26000;
const NEAR = 45;
const FAR = 420;

/** Blue-white to orange, the rarer colours less likely. */
const TINTS = [
  ['#9db9ff', 0.2], ['#cfdcff', 0.3], ['#ffffff', 0.25], ['#fff0d0', 0.15], ['#ffc78a', 0.1],
].map(([color, share]) => [new THREE.Color(color), share]);

/** Same sky at every visit. */
function seeded(seed) {
  let a = seed;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function pickTint(random) {
  let left = random();
  return (TINTS.find(([, share]) => (left -= share) <= 0) ?? TINTS[0])[0];
}

export class Stars extends THREE.Points {
  constructor(pixelRatio) {
    const random = seeded(4);
    const count = FIELD + BAND;
    const position = new Float32Array(count * 3);
    const color = new Float32Array(count * 3);
    const look = new Float32Array(count * 3); // size, brightness, twinkle phase
    for (let i = 0; i < count; i++) {
      const inBand = i >= FIELD;
      const angle = random() * Math.PI * 2;
      const height = inBand ? (random() + random() + random() + random() - 2) * 0.32 : random() * 2 - 1;
      const radius = NEAR + (FAR - NEAR) * (inBand ? 0.35 + 0.65 * random() : random() ** 1.5);
      const flat = Math.sqrt(1 - height * height);
      position.set([Math.cos(angle) * flat * radius, height * radius, Math.sin(angle) * flat * radius], i * 3);
      const rare = random() ** 9;
      pickTint(random).toArray(color, i * 3);
      look.set(inBand
        ? [1.9 + rare * 2, 0.22 + 0.4 * random(), random() * 6.3]
        : [2.5 + rare * 7, 0.5 + 0.5 * random(), random() * 6.3], i * 3);
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(position, 3));
    geometry.setAttribute('aColor', new THREE.BufferAttribute(color, 3));
    geometry.setAttribute('aLook', new THREE.BufferAttribute(look, 3));
    const material = new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      uniforms: { uTime: { value: 0 }, uPixelRatio: { value: pixelRatio } },
      vertexShader: `
        attribute vec3 aColor; attribute vec3 aLook;
        uniform float uTime; uniform float uPixelRatio;
        varying vec3 vColor;
        void main() {
          vec4 seen = modelViewMatrix * vec4(position, 1.0);
          float near = clamp(90.0 / -seen.z, 0.75, 1.7);
          float twinkle = 0.82 + 0.18 * sin(uTime * (0.6 + fract(aLook.z) * 1.6) + aLook.z);
          vColor = aColor * aLook.y * twinkle;
          gl_PointSize = aLook.x * near * uPixelRatio;
          gl_Position = projectionMatrix * seen;
        }`,
      fragmentShader: `
        varying vec3 vColor;
        void main() {
          float d = length(gl_PointCoord - 0.5) * 2.0;
          float light = exp(-d * d * 3.5) * (1.0 - smoothstep(0.8, 1.0, d));
          gl_FragColor = vec4(vColor * light * 2.0, 1.0);
        }`,
    });
    super(geometry, material);
    this.frustumCulled = false;
    this.rotation.set(0.5, 0, 0.62);
  }

  /** `rush` speeds the sky up while the tesseract folds or turns in 4D. */
  advance(dt, rush) {
    this.material.uniforms.uTime.value += dt;
    this.rotateY(dt * (0.004 + 0.12 * rush));
  }
}
