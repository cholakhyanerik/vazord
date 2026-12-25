// Город, снятый заранее: сетки зданий и картинки, на которых свет уже просчитан (см. папку studio).
import * as THREE from '../vendor/three.min.js';
import { bendy } from './models.js';

const BASE = 'static/city';
const SHADE = 150; // такое число в сетке дерева означает обычную яркость

/** Телефонам хватает картинок вдвое меньше: памяти уходит вчетверо меньше. */
const phone = matchMedia('(pointer: coarse)').matches || (navigator.deviceMemory ?? 8) < 4;
const DETAIL = phone ? 'sd' : 'hd';

const textures = new THREE.TextureLoader(), cache = new Map();
const once = (key, make) => {
  if (!cache.has(key)) cache.set(key, make());
  return cache.get(key);
};

export function picture(path, { repeat = false, anisotropy = 8 } = {}) {
  return once(path, async () => {
    const texture = await textures.loadAsync(`${BASE}/${path}.webp`);
    texture.colorSpace = THREE.SRGBColorSpace;
    texture.anisotropy = anisotropy;
    if (repeat) texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
    return texture;
  });
}

function mesh(name) {
  return once(`${name}.json`, async () => {
    const answer = await fetch(`${BASE}/${name}.json`);
    if (!answer.ok) throw new Error(`Нет модели ${name}`);
    // формат описан в studio/meshfile.py
    const { data: packed, ...head } = await answer.json(), data = Uint8Array.from(atob(packed), (c) => c.charCodeAt(0)).buffer;
    const grid = new Uint16Array(data, 0, head.n * 3), uv = new Uint16Array(data, head.n * 6, head.n * 2);
    const at = Math.ceil((head.n * 10) / 4) * 4;
    const index = head.wide ? new Uint32Array(data, at, head.t) : new Uint16Array(data, at, head.t);
    const place = new Float32Array(head.n * 3);
    for (let i = 0; i < place.length; i++) place[i] = head.low[i % 3] + (grid[i] / 65535) * head.span[i % 3];
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(place, 3));
    geometry.setAttribute('uv', new THREE.BufferAttribute(uv, 2, true));
    geometry.setIndex(new THREE.BufferAttribute(index, 1));
    if (head.shade) {
      const color = new Float32Array(head.n * 3);
      for (let i = 0; i < color.length; i++) color[i] = head.shade[Math.floor(i / 3)] / SHADE;
      geometry.setAttribute('color', new THREE.BufferAttribute(color, 3));
    }
    return { geometry, head };
  });
}

// ---------- решётки балконов ----------
const RAIL = 1.04; // м узора в одной картинке
let bars = null;

function railMaterial() {
  if (bars) return bars;
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 256;
  const pen = canvas.getContext('2d');
  pen.fillStyle = '#000';
  for (let i = 0; i < 8; i++) pen.fillRect(i * 32 + 13, 0, 6, 256);
  pen.fillRect(0, 0, 256, 13);
  pen.fillRect(0, 50, 256, 8);
  pen.fillRect(0, 232, 256, 8);
  pen.lineWidth = 5;
  for (let i = 0; i < 8; i++) {
    pen.beginPath();
    pen.arc(i * 32 + 32, 31, 12, 0, 7);
    pen.stroke();
  }
  const map = new THREE.CanvasTexture(canvas);
  map.wrapS = THREE.RepeatWrapping;
  map.anisotropy = 8;
  bars = bendy(new THREE.MeshBasicMaterial({ map, color: '#26272a', side: THREE.DoubleSide, alphaTest: 0.4, alphaToCoverage: true, toneMapped: false }));
  // у картинки берём только прозрачность
  const bent = bars.onBeforeCompile;
  bars.onBeforeCompile = (shader) => {
    bent(shader);
    shader.fragmentShader = shader.fragmentShader.replace('#include <map_fragment>', 'diffuseColor.a *= min(1.0, texture2D(map, vMapUv).a * 1.5);');
  };
  bars.customProgramCacheKey = () => 'bars';
  return bars;
}

function rails(list) {
  const position = [], uv = [], index = [];
  for (const [ax, y, az, bx, , bz, high] of list) {
    const n = position.length / 3, u = Math.hypot(bx - ax, bz - az) / RAIL;
    position.push(ax, y, az, bx, y, bz, bx, y + high, bz, ax, y + high, az);
    uv.push(0, 0, u, 0, u, 1, 0, 1);
    index.push(n, n + 1, n + 2, n, n + 2, n + 3);
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(position, 3));
  geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geometry.setIndex(index);
  return geometry;
}

/** Невидимый ящик по размеру здания: он только отбрасывает тень на улицу. */
const ghost = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false });
const ghosts = new THREE.BoxGeometry(1, 1, 1);

const spot = (() => {
  let made = null;
  return () => {
    if (made) return made;
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 64;
    const pen = canvas.getContext('2d'), paint = pen.createRadialGradient(32, 32, 4, 32, 32, 32);
    paint.addColorStop(0, 'rgba(8,8,12,.75)');
    paint.addColorStop(0.55, 'rgba(8,8,12,.5)');
    paint.addColorStop(1, 'rgba(8,8,12,0)');
    pen.fillStyle = paint;
    pen.fillRect(0, 0, 64, 64);
    made = {
      geometry: new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2),
      material: bendy(new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(canvas), transparent: true, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2 })),
    };
    return made;
  };
})();

/** Сияние фонаря и пятно света под ним: только вечером и ночью. */
let shine = null;
function glare(head) {
  if (!shine) {
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 128;
    const pen = canvas.getContext('2d'), paint = pen.createRadialGradient(64, 64, 2, 64, 64, 64);
    for (const [at, power] of [[0, 1], [0.12, 0.5], [0.35, 0.17], [1, 0]]) paint.addColorStop(at, `rgba(255,190,110,${power})`);
    pen.fillStyle = paint;
    pen.fillRect(0, 0, 128, 128);
    const map = new THREE.CanvasTexture(canvas);
    map.colorSpace = THREE.SRGBColorSpace;
    const light = (opacity) => bendy(new THREE.MeshBasicMaterial({ map, opacity, transparent: true, depthWrite: false, toneMapped: false, fog: false, blending: THREE.AdditiveBlending }));
    shine = { halo: [new THREE.PlaneGeometry(1, 1), light(0.95)], pool: [new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), light(0.5)] };
  }
  const top = head.low[1] + head.span[1], halo = new THREE.Mesh(...shine.halo), pool = new THREE.Mesh(...shine.pool);
  halo.position.set(0, top - 0.6, 0.3);
  halo.scale.setScalar(4.2);
  pool.position.set(0, 0.05, 0);
  pool.scale.set(13, 1, 13);
  for (const item of [halo, pool]) {
    item.frustumCulled = false;
    item.renderOrder = 3;
  }
  return [halo, pool];
}

/**
 * Модель города. kind: building — стоит у дороги и отбрасывает тень ящиком,
 * thing — машина или фонарь, tree — дерево с прозрачной листвой.
 */
export class Shot {
  constructor(name, kind, light, { geometry, head }, material) {
    Object.assign(this, { name, kind, light, geometry, head, material });
    if (head.rails?.length) this.rails = rails(head.rails);
    if (head.far && kind !== 'thing') {
      // те же вершины, но рисуем только начало списка треугольников
      this.far = new THREE.BufferGeometry();
      this.far.attributes = geometry.attributes;
      this.far.index = geometry.index;
      this.far.setDrawRange(0, head.far);
    }
  }

  static async load(name, kind, light) {
    const tail = light === 'day' ? '' : `_${light}`;
    const [body, map] = await Promise.all([mesh(name), picture(kind === 'tree' ? `leaves${tail}` : `${DETAIL}/${name}${tail}`)]);
    const material = await once(`material ${kind === 'tree' ? 'tree' : name}${tail}`, async () => bendy(new THREE.MeshBasicMaterial(
      kind === 'tree'
        ? { map, vertexColors: true, side: THREE.DoubleSide, alphaTest: 0.42, alphaToCoverage: true, toneMapped: false }
        : { map, toneMapped: false },
    )));
    return new Shot(name, kind, light, body, material);
  }

  make() {
    const group = new THREE.Group(), { head } = this;
    const add = (geometry, material, cast = false) => {
      const item = new THREE.Mesh(geometry, material);
      item.frustumCulled = false; // из-за изгиба мира обычная проверка ошибается
      item.castShadow = item.userData.cast = cast;
      group.add(item);
      return item;
    };
    const body = add(this.geometry, this.material, this.kind !== 'building');
    if (this.far) Object.assign(body.userData, { geometry: this.geometry, far: this.far });
    if (this.rails) add(this.rails, railMaterial());
    const [w, h, d] = head.span, [x, y, z] = head.low;
    if (this.kind === 'building') {
      const box = add(ghosts, ghost, true);
      box.userData.always = true; // тень домов видна по всей улице
      const deep = 9, front = head.front ?? 0;
      // выше — и тень накрыла бы всю дорогу: по ней стало бы скучно бежать
      const high = Math.min(h, 13);
      box.scale.set(w, high, deep);
      box.position.set(x + w / 2, y + high / 2, front - deep / 2 - 0.1);
    } else if (head.blob) {
      const { geometry, material } = spot(), shadow = add(geometry, material);
      shadow.scale.set(w * 1.35, 1, d * 1.15);
      shadow.position.set(x + w / 2, 0.02, z + d / 2);
      shadow.renderOrder = 1;
    }
    if (this.light !== 'day' && this.name.startsWith('lantern')) group.add(...glare(head));
    return group;
  }
}
