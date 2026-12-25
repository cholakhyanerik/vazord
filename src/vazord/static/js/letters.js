// Буквы слова дня: гранатовые плитки с армянскими буквами.
import * as THREE from '../vendor/three.min.js';
import { bendy } from './models.js';

const SIZE = 1.15;

export class LetterPool {
  constructor(world) {
    this.world = world;
    this.faces = new Map();
    this.tile = new THREE.BoxGeometry(SIZE, SIZE, 0.2);
    this.edge = bendy(new THREE.MeshLambertMaterial({ color: '#8f1230' }));
    this.free = [];
  }

  face(char) {
    if (!this.faces.has(char)) {
      const canvas = document.createElement('canvas'), pen = canvas.getContext('2d');
      canvas.width = canvas.height = 128;
      pen.fillStyle = '#c8203f';
      pen.fillRect(0, 0, 128, 128);
      pen.strokeStyle = '#ffc933';
      pen.lineWidth = 9;
      pen.strokeRect(9, 9, 110, 110);
      pen.fillStyle = '#fff6e8';
      pen.font = '800 82px "Noto Sans Armenian", sans-serif';
      pen.textAlign = 'center';
      const box = pen.measureText(char);
      pen.fillText(char, 64, 64 + (box.actualBoundingBoxAscent - box.actualBoundingBoxDescent) / 2);
      const map = new THREE.CanvasTexture(canvas);
      map.colorSpace = THREE.SRGBColorSpace;
      // немного своего света, чтобы буква читалась и вечером
      this.faces.set(char, bendy(new THREE.MeshLambertMaterial({ map, emissive: '#ffffff', emissiveMap: map, emissiveIntensity: 0.35 })));
    }
    return this.faces.get(char);
  }

  take(char) {
    const mesh = this.free.pop() ?? new THREE.Mesh(this.tile, []);
    const face = this.face(char);
    mesh.material = [this.edge, this.edge, this.edge, this.edge, face, face];
    mesh.castShadow = true;
    mesh.frustumCulled = false;
    mesh.visible = true;
    if (!mesh.parent) this.world.add(mesh);
    return mesh;
  }

  give(mesh) {
    mesh.visible = false;
    this.free.push(mesh);
  }
}
