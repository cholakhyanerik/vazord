// Персонаж: суставы и движения описаны на Python (см. vazord/characters).
import * as THREE from '../vendor/three.min.js';
import { Blueprint } from './models.js';

const RAD = Math.PI / 180, TURN = Math.PI * 2;
const PROPS = ['x', 'y', 'z', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz'];

export class Puppet {
  constructor(spec) {
    this.spec = spec;
    this.root = new THREE.Group();
    this.cycle = 0;
    this.weights = { idle: 1, run: 0, jump: 0, slide: 0, fall: 0 };
    const byName = new Map();
    this.bones = spec.bones.map((bone) => {
      const node = new THREE.Group();
      if (bone.parts.length) node.add(new Blueprint(bone.parts).make());
      (byName.get(bone.parent) ?? this.root).add(node);
      byName.set(bone.name, node);
      return { node, at: bone.at, moves: Object.entries(bone.moves) };
    });
    this.gear = spec.gear.map((item) => ({ ...item, node: byName.get(item.bone), model: null }));
    this.pose();
  }

  /** Надевает снаряжение по уровням прокачки: { jump: 3, … }. Старшая вещь заменяет младшую. */
  wear(levels) {
    const best = new Map();
    for (const item of this.gear) {
      const place = `${item.stat} ${item.bone}`;
      if (item.level <= levels[item.stat] && item.level > (best.get(place)?.level ?? 0)) best.set(place, item);
    }
    const worn = new Set(best.values());
    for (const item of this.gear) {
      if (worn.has(item) && !item.model) {
        item.model = new Blueprint(item.parts).make();
        item.node.add(item.model);
      }
      if (item.model) item.model.visible = worn.has(item);
    }
  }

  /** state — что делает персонаж, rate — циклов в секунду. */
  update(dt, state, rate) {
    this.cycle += dt * rate;
    const k = 1 - Math.exp(-dt * (state === 'slide' || state === 'jump' ? 26 : 15));
    for (const name in this.weights) this.weights[name] += ((name === state ? 1 : 0) - this.weights[name]) * k;
    this.pose();
  }

  pose() {
    const sum = {};
    for (const { node, at, moves } of this.bones) {
      for (const prop of PROPS) sum[prop] = 0;
      for (const [state, list] of moves) {
        const weight = this.weights[state];
        if (weight < 0.001) continue;
        for (const [prop, base, amp, freq, phase] of list) {
          sum[prop] += weight * (base + amp * Math.sin(TURN * (freq * this.cycle + phase)));
        }
      }
      node.position.set(at[0] + sum.x, at[1] + sum.y, at[2] + sum.z);
      node.rotation.set(sum.rx * RAD, sum.ry * RAD, sum.rz * RAD);
      node.scale.set(1 + sum.sx, 1 + sum.sy, 1 + sum.sz);
    }
  }
}
