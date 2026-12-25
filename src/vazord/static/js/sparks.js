// Пыль, искры и осколки одним набором кубиков.
import * as THREE from '../vendor/three.min.js';
import { bendy } from './models.js';

const COUNT = 90;

export class Sparks {
  constructor(world) {
    this.mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), bendy(new THREE.MeshLambertMaterial()), COUNT);
    this.mesh.frustumCulled = false;
    this.bits = Array.from({ length: COUNT }, () => ({ life: 0 }));
    this.next = 0;
    this.dummy = new THREE.Object3D();
    this.color = new THREE.Color();
    for (let i = 0; i < COUNT; i++) this.mesh.setColorAt(i, this.color);
    world.add(this.mesh);
  }

  burst(x, y, s, count, colors, power = 4, size = 0.12) {
    for (let n = 0; n < count; n++) {
      const i = this.next++ % COUNT, angle = Math.random() * Math.PI * 2;
      Object.assign(this.bits[i], {
        x, y, z: -s, life: 1, size: size * (0.6 + Math.random() * 0.8), spin: Math.random() * 9,
        vx: Math.cos(angle) * power * Math.random(), vy: power * (0.4 + Math.random() * 0.8),
        vz: Math.sin(angle) * power * Math.random() - power * 0.8,
      });
      this.mesh.setColorAt(i, this.color.set(colors[n % colors.length]));
    }
    this.mesh.instanceColor.needsUpdate = true;
  }

  update(dt) {
    this.bits.forEach((bit, i) => {
      if (bit.life > 0) {
        bit.life -= dt * 1.9;
        bit.vy -= 13 * dt;
        bit.x += bit.vx * dt;
        bit.y = Math.max(0.03, bit.y + bit.vy * dt);
        bit.z += bit.vz * dt;
        this.dummy.position.set(bit.x, bit.y, bit.z);
        this.dummy.rotation.set(bit.life * bit.spin, bit.life * bit.spin, 0);
      }
      this.dummy.scale.setScalar(Math.max(0, bit.life) * (bit.size ?? 0));
      this.dummy.updateMatrix();
      this.mesh.setMatrixAt(i, this.dummy.matrix);
    });
    this.mesh.instanceMatrix.needsUpdate = true;
  }
}
