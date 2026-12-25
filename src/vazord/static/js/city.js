// Ереван вдоль дороги: дома, тротуары, деревья, машины, арки с названиями мест.
import * as THREE from '../vendor/three.min.js';
import { Blueprint, Pool, bendy } from './models.js';
import { Shot, picture } from './scenery.js';

const TILE = 24, PROP_STEP = 8, CAR_STEP = 6.4, BEHIND = 36;
const SHADOWS = 60; // м: дальше тени от деревьев и машин не видны
const ROAD_EDGE = 3.8, PARKING = 2.3, KERB = 0.16;
const GATE_AT = 14; // арка стоит чуть дальше начала места
const SIZES = { asphalt: 4, basalt: 3.6, granite: 4.2, carpet: 7.5, kerb: 2 }; // м в одной картинке покрытия

const GATE = (() => {
  const wall = '#8f6a5a', trim = '#c9ab98', parts = [];
  const box = (color, stone, w, h, d, x, y, z) => parts.push(['box', color, w, h, d, x, y, z, 0, 0, 0, 1, stone]);
  for (const x of [-7.1, 7.1]) {
    box(wall, 1, 1.5, 7.4, 1.5, x, 0, 0);
    box(trim, 0, 1.8, 0.8, 1.8, x, 0, 0);
    box(trim, 0, 1.8, 0.35, 1.8, x, 6.5, 0);
  }
  box(wall, 1, 16.6, 1.8, 1.4, 0, 7.3, 0);
  box(trim, 0, 17.2, 0.4, 1.9, 0, 9.1, 0);
  box(trim, 0, 16.8, 0.22, 1.7, 0, 7.2, 0);
  return parts;
})();

const random = (n) => Math.abs(Math.sin(n * 91.345) * 47453.5453) % 1;

/** Кусок улицы длиной TILE: дорога, разметка, бордюр, тротуар. Начинается в нуле и идёт вперёд. */
class Ground {
  constructor(place, maps) {
    this.layers = [];
    const parking = place.cars.length > 0, edge = ROAD_EDGE + (parking ? PARKING : 0), far = 46;
    const flat = (map, size, strips, extra = {}) => {
      const position = [], uv = [], normal = [], index = [];
      for (const [x0, x1, y0, y1 = y0, z0 = 0, z1 = TILE] of strips) {
        const n = position.length / 3, steep = Math.abs(y1 - y0) > 1e-4, rows = steep ? 1 : 8;
        for (let j = 0; j <= rows; j++) {
          const z = z0 + ((z1 - z0) * j) / rows;
          position.push(x0, y0, -z, x1, y1, -z);
          uv.push(...(steep ? [0, z / size, 0.12, z / size] : [x0 / size, z / size, x1 / size, z / size]));
          const side = steep ? Math.sign(y1 - y0) * Math.sign(x0 + x1) * -1 : 0;
          normal.push(side, steep ? 0 : 1, 0, side, steep ? 0 : 1, 0);
          if (j) {
            const k = n + (j - 1) * 2;
            index.push(k, k + 1, k + 3, k, k + 3, k + 2);
          }
        }
      }
      const geometry = new THREE.BufferGeometry();
      geometry.setAttribute('position', new THREE.Float32BufferAttribute(position, 3));
      geometry.setAttribute('normal', new THREE.Float32BufferAttribute(normal, 3));
      geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      geometry.setIndex(index);
      this.layers.push([geometry, bendy(new THREE.MeshLambertMaterial({ map, side: THREE.DoubleSide, ...extra }))]);
    };
    const raised = place.road !== place.walk; // пешеходная улица — без бордюра
    if (raised) {
      flat(maps[place.road], SIZES[place.road], [[-edge, edge, 0]]);
      flat(maps[place.walk], SIZES[place.walk], [[-far, -edge - 0.18, KERB], [edge + 0.18, far, KERB]]);
      flat(maps.kerb, SIZES.kerb, [[-edge - 0.18, -edge, KERB], [edge, edge + 0.18, KERB], [-edge, -edge + 0.001, KERB, 0], [edge - 0.001, edge, 0, KERB]]);
      const dashes = [];
      for (const x of [-1.2, 1.2]) for (let z = 1; z < TILE; z += 6) dashes.push([x - 0.06, x + 0.06, 0.006, 0.006, z, z + 2.6]);
      for (const x of [-1, 1]) dashes.push([x * (ROAD_EDGE - 0.02) - 0.06, x * (ROAD_EDGE - 0.02) + 0.06, 0.006]);
      flat(maps[place.road], 1.3, dashes, { color: new THREE.Color(5.4, 5.3, 5.0), polygonOffset: true, polygonOffsetFactor: -2 });
    } else {
      flat(maps[place.road], SIZES[place.road], [[-far, far, 0]]);
      const lines = [-ROAD_EDGE, -1.2, 1.2, ROAD_EDGE].map((x) => [x - 0.11, x + 0.11, 0.005]);
      flat(maps.basalt, SIZES.basalt, lines, { polygonOffset: true, polygonOffsetFactor: -2 });
    }
  }

  make() {
    const group = new THREE.Group();
    for (const [geometry, material] of this.layers) {
      const item = new THREE.Mesh(geometry, material);
      item.receiveShadow = true;
      item.frustumCulled = false;
      group.add(item);
    }
    return group;
  }
}

export class City {
  constructor(content, world, language) {
    this.world = world;
    this.view = content.rules.view;
    this.places = content.places;
    this.obstacles = content.obstacles;
    this.pools = new Map();
    this.gatePool = new Pool(new Blueprint(GATE), world);
    this.things = [];
    this.signs = new Map();
    this.route = [];
    this.setLanguage(language);
  }

  /** Насколько далеко строим улицу: дымка подходит ближе, и обрыва не видно. */
  setReach(part, fog) {
    this.view *= part / (this.reach ?? 1);
    fog.far *= part / (this.reach ?? 1);
    fog.near *= part / (this.reach ?? 1);
    this.reach = part;
  }

  /** Загружает всё, что нужно карте. Уже загруженное повторно не качается. */
  async load(map) {
    const jobs = [];
    const need = (model, kind) => {
      const key = `${model} ${map.light}`;
      if (!this.pools.has(key)) {
        jobs.push(Shot.load(model, kind, map.light).then((shot) => this.pools.set(key, new Pool(shot, this.world))));
      }
    };
    for (const { key } of this.obstacles) need(key, 'thing');
    const grounds = {};
    for (const place of this.places.filter((p) => map.places.includes(p.key))) {
      for (const thing of [...place.blocks, ...place.landmarks]) if (!map.skip.includes(thing.model)) need(thing.model, 'building');
      for (const prop of [...place.left, ...place.right]) need(prop.model, prop.tree ? 'tree' : 'thing');
      for (const car of place.cars) for (const side of ['l', 'r']) need(`${car}_${side}`, 'thing');
      for (const name of [place.road, place.walk, 'kerb', 'basalt']) {
        jobs.push(picture(`ground/${name}`, { repeat: true, anisotropy: 16 }).then((texture) => { grounds[name] = texture; }));
      }
    }
    await Promise.all(jobs);
    for (const place of this.places.filter((p) => map.places.includes(p.key))) {
      const key = `ground ${place.key}`;
      if (!this.pools.has(key)) this.pools.set(key, new Pool(new Ground(place, grounds), this.world));
    }
  }

  /** Карта — это список мест, которые повторяются по кругу. Перед этим её нужно загрузить. */
  setMap(map) {
    this.clear();
    const pool = (thing) => ({ ...thing, pool: this.pools.get(`${thing.model} ${map.light}`) });
    let from = 0;
    this.route = map.places.map((key) => {
      const place = this.places.find((p) => p.key === key), start = from;
      from += place.length;
      const kerb = ROAD_EDGE + (place.cars.length ? PARKING : 0);
      return {
        ...place,
        from: start,
        kerb,
        ground: this.pools.get(`ground ${key}`),
        blocks: place.blocks.map(pool),
        landmarks: place.landmarks.filter((m) => !map.skip.includes(m.model)).map(pool),
        props: { '-1': place.left.map(pool), 1: place.right.map(pool) },
        parked: { '-1': place.cars.map((car) => pool({ model: `${car}_l` })), 1: place.cars.map((car) => pool({ model: `${car}_r` })) },
      };
    });
    this.total = from;
    this.reset();
  }

  setLanguage(language) {
    this.language = language;
    for (const place of this.places) {
      const canvas = document.createElement('canvas');
      canvas.width = 1024;
      canvas.height = 112;
      const pen = canvas.getContext('2d');
      let size = 74;
      do pen.font = `800 ${size}px Unbounded, "Noto Sans Armenian", sans-serif`;
      while (pen.measureText(place.name[language]).width > 980 && (size -= 4) > 20);
      pen.textAlign = 'center';
      pen.textBaseline = 'middle';
      pen.fillStyle = '#fff6e8';
      pen.fillText(place.name[language], 512, 60);
      const texture = new THREE.CanvasTexture(canvas);
      texture.colorSpace = THREE.SRGBColorSpace;
      texture.anisotropy = 4;
      const old = this.signs.get(place.key);
      if (old) {
        old.map.dispose();
        old.map = texture;
      } else this.signs.set(place.key, bendy(new THREE.MeshBasicMaterial({ map: texture, transparent: true, toneMapped: false })));
    }
  }

  clear() {
    for (const thing of this.things) thing.pool.give(thing.mesh);
    this.things = [];
  }

  reset() {
    this.clear();
    this.groundTo = -48;
    this.propTo = -32;
    this.carTo = -25.6;
    this.gateTo = 1; // у первого места арка не нужна: игрок сам его выбрал
    this.sides = [{ side: -1, to: -40 }, { side: 1, to: -40 }];
  }

  /** Место на расстоянии s: маршрут идёт по кругу. */
  at(s) {
    s = Math.max(0, s); // позади старта — то же место, что и на старте
    const lap = Math.floor(s / this.total), inside = s - lap * this.total;
    const place = this.route.findLast((p) => p.from <= inside);
    return { place, start: lap * this.total + place.from, inside: inside - place.from };
  }

  add(pool, x, s, turn, length, y = 0) {
    const mesh = pool.take();
    mesh.position.set(x, y, -s);
    mesh.rotation.y = turn;
    this.things.push({ mesh, pool, end: s + length });
    return mesh;
  }

  spawn(s) {
    const far = s + this.view;
    while (this.groundTo < far) {
      this.add(this.at(this.groundTo + 1).place.ground, 0, this.groundTo, 0, TILE);
      this.groundTo += TILE;
    }
    while (this.propTo < far) {
      const { place } = this.at(this.propTo), n = Math.round(this.propTo / PROP_STEP) + 100;
      for (const side of [-1, 1]) {
        const row = place.props[side];
        if (!row.length) continue;
        const prop = row[(n + (side > 0 ? 1 : 0)) % row.length];
        const turn = prop.tree ? (random(n * 3 + side) - 0.5) * 0.7 : 0;
        this.add(prop.pool, side * (place.kerb + prop.off), this.propTo + (random(n * 7 + side) - 0.5) * 1.2, turn, 4, KERB);
      }
      this.propTo += PROP_STEP;
    }
    while (this.carTo < far) {
      const { place } = this.at(this.carTo), n = Math.round(this.carTo / CAR_STEP) + 100;
      if (place.cars.length) for (const side of [-1, 1]) {
        const luck = random(n * 2 + side);
        if (luck < 0.24) continue; // место свободно
        const row = place.parked[side];
        this.add(row[Math.floor(luck * 997) % row.length].pool, side * (ROAD_EDGE + PARKING / 2 + 0.05), this.carTo, 0, 3);
      }
      this.carTo += CAR_STEP;
    }
    for (const line of this.sides) while (line.to < far) this.build(line);
    // арки отмечают переход между местами, поэтому на карте из одного места их нет
    while (this.route.length > 1) {
      const lap = Math.floor(this.gateTo / this.route.length), place = this.route[this.gateTo % this.route.length];
      const s0 = lap * this.total + place.from + GATE_AT;
      if (s0 > far) break;
      const gate = this.add(this.gatePool, 0, s0, 0, 2);
      if (!gate.sign) {
        gate.sign = new THREE.Mesh(new THREE.PlaneGeometry(12.6, 1.38, 12, 1), this.signs.get(place.key));
        gate.sign.position.set(0, 8.24, 0.74);
        gate.sign.frustumCulled = false;
        gate.add(gate.sign);
      }
      gate.sign.material = this.signs.get(place.key);
      this.gateTo++;
    }
  }

  build(line) {
    const { place, start, inside } = this.at(line.to), { side } = line;
    const mark = place.landmarks.find((m) => m.side === side && start + m.at * place.length >= line.to - 0.5);
    const wall = mark ? start + mark.at * place.length : start + place.length;
    const put = (thing) => {
      this.add(thing.pool, side * (place.wall + (thing.setback ?? 0)), line.to + thing.width / 2, (-side * Math.PI) / 2, thing.width);
      line.to += thing.width;
    };
    if (mark && wall - line.to < 1) {
      line.to = wall;
      put(mark);
      return;
    }
    const fits = place.blocks.filter((b) => b.side === side && line.to + b.width <= wall);
    if (fits.length) {
      // соседние дома разные, и на двух сторонах улицы они не стоят парами
      line.count = (line.count ?? 0) + 1;
      put(fits[line.count % fits.length]);
      line.to = Math.min(wall, line.to + (random(line.to + inside) < 0.22 ? 4.5 : 0.03)); // иногда — переулок
      if (line.to === wall && !mark) line.to += 0.01;
      return;
    }
    line.to = mark ? wall : wall + 0.01;
  }

  update(s) {
    this.spawn(s);
    this.things = this.things.filter((thing) => {
      if (thing.end > s - BEHIND) {
        // тень нужна только у того, что рядом: дальше её всё равно не видно
        const near = -thing.mesh.position.z < s + SHADOWS;
        if (thing.near !== near) {
          thing.near = near;
          for (const layer of thing.mesh.children) {
            const { always, cast, geometry, far } = layer.userData;
            if (!always) layer.castShadow = near && cast === true;
            if (far) layer.geometry = near ? geometry : far; // вдали хватает крупных деталей
          }
        }
        return true;
      }
      thing.pool.give(thing.mesh);
      return false;
    });
  }
}
