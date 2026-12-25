// Собирает модели, описанные на Python (см. vazord/model.py), в геометрию three.js.
import * as THREE from '../vendor/three.min.js';

const RAD = Math.PI / 180;

/** Изгиб мира: чем дальше точка, тем сильнее она уходит вниз и вбок. */
export const bend = { value: new THREE.Vector2(0, -0.00016) };

function bendShader(shader) {
  shader.uniforms.uBend = bend;
  shader.vertexShader = 'uniform vec2 uBend;\n' + shader.vertexShader.replace(
    '#include <project_vertex>',
    `#include <project_vertex>
     float bendFar = max(0.0, -mvPosition.z - 12.0);
     mvPosition.xy += uBend * bendFar * bendFar;
     gl_Position = projectionMatrix * mvPosition;`,
  );
}

export function bendy(material) {
  material.onBeforeCompile = bendShader;
  return material;
}

/** Кладка: камни разных оттенков и швы между ними. Вдали рисунок гаснет, чтобы не рябило. */
const MASONRY = `
  float stoneHash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  vec3 masonry(vec3 color) {
    if (vSkin < 0.5) return color;
    vec3 n = abs(vNorm);
    vec2 uv = n.y > 0.6 ? vSpot.xz / 0.9 : vec2(n.x > n.z ? vSpot.z : vSpot.x, vSpot.y) / vec2(0.62, 0.31);
    uv.x += n.y > 0.6 ? 0.0 : 0.5 * mod(floor(uv.y), 2.0);
    vec2 cell = floor(uv), inside = fract(uv), edge = min(inside, 1.0 - inside), width = fwidth(uv);
    float tone = stoneHash(cell);
    float seam = smoothstep(0.0, 0.04, edge.x) * smoothstep(0.0, 0.07, edge.y);
    float near = 1.0 - smoothstep(0.22, 0.75, max(width.x, width.y));
    return mix(color, color * (0.72 + 0.5 * tone) * mix(0.6, 1.0, seam), near);
  }`;

function surface(material) {
  material.onBeforeCompile = (shader) => {
    bendShader(shader);
    shader.vertexShader = 'attribute float skin;\nvarying float vSkin;\nvarying vec3 vSpot, vNorm;\n'
      + shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvSkin = skin; vSpot = position; vNorm = normal;');
    shader.fragmentShader = 'varying float vSkin;\nvarying vec3 vSpot, vNorm;\n' + MASONRY + '\n'
      + shader.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb = masonry(diffuseColor.rgb);');
  };
  material.customProgramCacheKey = () => 'surface';
  return material;
}

const solid = surface(new THREE.MeshLambertMaterial({ vertexColors: true }));
/** Монеты и бонусы чуть светятся сами: их должно быть видно и ночью. */
const shiny = surface(new THREE.MeshLambertMaterial({ vertexColors: true, emissive: '#ffb347', emissiveIntensity: 0.16 }));

const shapes = new Map();

function shapeOf(kind, taper, size) {
  const detail = size > 0.35 ? 16 : 8;
  const key = `${kind}|${taper}|${detail}`;
  if (!shapes.has(key)) {
    shapes.set(key, {
      box: () => new THREE.BoxGeometry(1, 1, 1),
      ball: () => new THREE.SphereGeometry(0.5, detail, Math.max(6, Math.round(detail * 0.7))),
      tube: () => new THREE.CylinderGeometry(0.5 * taper, 0.5, 1, detail),
    }[kind]());
  }
  return shapes.get(key);
}

const matrix = new THREE.Matrix4(), rotation = new THREE.Quaternion(), euler = new THREE.Euler();
const centre = new THREE.Vector3(), scale = new THREE.Vector3(), point = new THREE.Vector3(), tint = new THREE.Color();

function merge(parts) {
  const pieces = parts.map((part) => {
    const [kind, color, w, h, d, x, y, z, rx, ry, rz, taper, stone = 0] = part;
    return { color, stone, size: [w, h, d], at: [x, y + h / 2, z], turn: [rx, ry, rz], shape: shapeOf(kind, taper, Math.max(w, d)) };
  });
  let vertices = 0, indices = 0;
  for (const { shape } of pieces) {
    vertices += shape.attributes.position.count;
    indices += shape.index.count;
  }
  const position = new Float32Array(vertices * 3), normal = new Float32Array(vertices * 3);
  const color = new Float32Array(vertices * 3), skins = new Float32Array(vertices), index = new Uint32Array(indices);
  let v = 0, i = 0;
  for (const piece of pieces) {
    const { shape, size, at, turn } = piece;
    rotation.setFromEuler(euler.set(turn[0] * RAD, turn[1] * RAD, turn[2] * RAD));
    matrix.compose(centre.set(...at), rotation, scale.set(...size));
    tint.set(piece.color);
    const p = shape.attributes.position, q = shape.attributes.normal;
    for (let k = 0; k < p.count; k++) {
      point.fromBufferAttribute(p, k).applyMatrix4(matrix).toArray(position, (v + k) * 3);
      color.set([tint.r, tint.g, tint.b], (v + k) * 3);
      point.fromBufferAttribute(q, k).divide(scale).applyQuaternion(rotation).normalize().toArray(normal, (v + k) * 3);
      skins[v + k] = piece.stone;
    }
    for (let k = 0; k < shape.index.count; k++) index[i + k] = shape.index.array[k] + v;
    v += p.count;
    i += shape.index.count;
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(position, 3));
  geometry.setAttribute('normal', new THREE.BufferAttribute(normal, 3));
  geometry.setAttribute('color', new THREE.BufferAttribute(color, 3));
  geometry.setAttribute('skin', new THREE.BufferAttribute(skins, 1));
  geometry.setIndex(new THREE.BufferAttribute(index, 1));
  geometry.computeBoundingSphere();
  return geometry;
}

/** Чертёж модели: геометрия строится один раз, а копий можно поставить сколько угодно. */
export class Blueprint {
  constructor(parts, { bright = false } = {}) {
    this.parts = parts;
    this.bright = bright;
  }

  make() {
    this.geometry ??= merge(this.parts);
    const mesh = new THREE.Mesh(this.geometry, this.bright ? shiny : solid);
    mesh.castShadow = mesh.userData.cast = true;
    mesh.receiveShadow = true;
    mesh.frustumCulled = false; // из-за изгиба мира обычная проверка ошибается
    return new THREE.Group().add(mesh);
  }
}

/** Склад готовых копий, чтобы не создавать объекты посреди забега. */
export class Pool {
  constructor(blueprint, parent) {
    this.blueprint = blueprint;
    this.parent = parent;
    this.free = [];
  }

  take() {
    const item = this.free.pop() ?? this.blueprint.make();
    item.visible = true;
    item.rotation.set(0, 0, 0);
    item.scale.set(1, 1, 1);
    if (!item.parent) this.parent.add(item);
    return item;
  }

  give(item) {
    item.visible = false;
    this.free.push(item);
  }
}
