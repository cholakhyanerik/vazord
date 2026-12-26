// Сцена: камера, солнце, небо и Арарат.
import * as THREE from '../vendor/three.min.js';
import { bend } from './models.js';
import { picture } from './scenery.js';

/** Откуда светит солнце. То же направление, что в studio/stage.py: иначе тени разойдутся с домами. */
const SUN = new THREE.Vector3(0.4, 0.72, -0.57).normalize();

// Плёночная кривая — та же, через которую проведены снимки зданий (studio/finish.py)
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace(
  /vec3 CustomToneMapping\( vec3 color \) \{[^}]*\}/,
  `vec3 CustomToneMapping( vec3 color ) {
    vec3 x = color * toneMappingExposure;
    return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
  }`,
);

/** Небо — часть сферы перед камерой: назад бегун никогда не смотрит. */
function skyPatch() {
  const WIDE = 2.62, LOW = -0.05, HIGH = 1.1, NX = 40, NY = 20, position = [], uv = [], index = [];
  for (let j = 0; j <= NY; j++) for (let i = 0; i <= NX; i++) {
    const az = (i / NX - 0.5) * WIDE, el = LOW + ((HIGH - LOW) * j) / NY;
    position.push(900 * Math.sin(az) * Math.cos(el), 900 * Math.sin(el), -900 * Math.cos(az) * Math.cos(el));
    uv.push(i / NX, j / NY);
    if (i && j) {
      const k = j * (NX + 1) + i;
      index.push(k - NX - 2, k - NX - 1, k, k - NX - 2, k, k - 1);
    }
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(position, 3));
  geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geometry.setIndex(index);
  const sky = new THREE.Mesh(geometry, new THREE.MeshBasicMaterial({ fog: false, depthWrite: false, toneMapped: false }));
  sky.frustumCulled = false;
  sky.renderOrder = -3;
  return sky;
}

/** Плоский дальний вид: Арарат или здание в конце улицы. */
function backdrop(order) {
  const plane = new THREE.Mesh(
    new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0),
    new THREE.MeshBasicMaterial({ transparent: true, fog: false, depthWrite: false, toneMapped: false }),
  );
  plane.renderOrder = order;
  plane.frustumCulled = false;
  plane.visible = false;
  return plane;
}

export class Stage {
  constructor(canvas) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFShadowMap;
    this.renderer.toneMapping = THREE.CustomToneMapping;
    this.renderer.toneMappingExposure = 0.56;
    this.scene = new THREE.Scene();
    this.scene.fog = new THREE.Fog('#ffffff', 46, 235);
    this.camera = new THREE.PerspectiveCamera(60, 1, 0.1, 1600);
    this.camera.position.set(0, 1.9, 4.6);
    this.look = new THREE.Vector3(0, 0.9, 0);
    this.shake = 0;
    // где в меню стоит персонаж: над панелью (0 — верх экрана, 1 — низ) или справа от неё (0 — центр, 1 — край)
    this.floorAt = 0.66;
    this.sideAt = 0.32;

    this.sky = skyPatch();
    this.mountain = backdrop(-2);
    this.view = backdrop(-1);
    this.backdrop = new THREE.Group();
    this.backdrop.add(this.sky, this.mountain, this.view);
    this.scene.add(this.backdrop);

    this.fill = new THREE.HemisphereLight('#ffffff', '#ffffff', 1);
    this.sun = new THREE.DirectionalLight('#ffffff', 1);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(1024, 4096);
    this.sun.position.copy(SUN).multiplyScalar(120).add(new THREE.Vector3(0, 0, -62));
    this.sun.target.position.set(0, 0, -62);
    this.sun.shadow.camera.up.set(0, 0, -1); // длинная сторона карты теней — вдоль улицы
    Object.assign(this.sun.shadow.camera, { left: -19, right: 19, top: 70, bottom: -70, near: 1, far: 230 });
    this.sun.shadow.bias = -0.0006;
    this.sun.shadow.normalBias = 0.05;
    this.scene.add(this.fill, this.sun, this.sun.target);

    // качество: снижается само, если устройство не успевает
    this.quality = 0;
    this.slowFrames = 0;
    this.average = 1 / 60;
    this.resize();
    addEventListener('resize', () => this.resize());
  }

  resize() {
    const { clientWidth: width, clientHeight: height } = this.renderer.domElement; // на очень широком экране поле уже окна
    const ratio = Math.min(devicePixelRatio || 1, [2, 1.5, 1.2, 1][this.quality]);
    this.renderer.setPixelRatio(ratio);
    this.renderer.setSize(width, height, false);
    this.camera.aspect = width / height;
    this.portrait = width < height;
    this.camera.fov = this.portrait ? 64 : 52;
    this.camera.updateProjectionMatrix();
  }

  watchSpeed(dt) {
    this.average += (dt - this.average) * 0.05;
    this.slowFrames = this.average > 1 / 42 ? this.slowFrames + 1 : 0;
    if (this.slowFrames > 90 && this.quality < 3) {
      this.quality++;
      this.slowFrames = 0;
      this.average = 1 / 60;
      if (this.quality === 2) {
        this.sun.castShadow = false;
      }
      this.resize();
      this.onQuality?.(this.quality);
    }
  }

  /** Картинки неба и дальнего вида, нужные карте. */
  static async load(map) {
    const [sky, ararat, view] = await Promise.all([
      picture(`sky_${map.light}`), map.ararat ? picture(`ararat_${map.light}`) : null, map.view ? picture(`view_${map.view}_${map.light}`) : null,
    ]);
    return { sky, ararat, view };
  }

  setMap(map, light, { sky, ararat, view }) {
    const show = (plane, texture, width, x, y, z) => {
      plane.visible = Boolean(texture);
      if (!texture) return;
      plane.material.map = texture;
      plane.material.needsUpdate = true;
      plane.scale.set(width, (width * texture.image.height) / texture.image.width, 1);
      plane.position.set(x, y, z);
    };
    this.sky.material.map = sky;
    this.sky.material.needsUpdate = true;
    show(this.mountain, ararat, 900, -40, -30, -800);
    show(this.view, view, map.viewWide, 0, map.viewLow, -300);
    this.scene.fog.color.set(light.haze);
    Object.assign(this.scene.fog, { near: light.near, far: light.far });
    const tint = (lamp, color, values) => {
      lamp.intensity = Math.max(...values);
      color.setRGB(...values.map((v) => v / lamp.intensity));
    };
    tint(this.sun, this.sun.color, light.sun);
    tint(this.fill, this.fill.color, light.sky);
    this.fill.groundColor.setRGB(...light.ground.map((v) => v / this.fill.intensity));
  }

  follow(dt, x, y, running, distance) {
    const p = this.portrait;
    // в меню на телефоне персонаж встаёт ровно над панелью, какой бы высоты она ни была
    const tan = Math.tan((this.camera.fov * Math.PI) / 360), back = p ? 5.4 * Math.max(1, 0.5 / this.floorAt) : 4.6;
    const down = Math.atan(1.5 / back) + Math.atan((1 - 2 * this.floorAt) * tan);
    const side = p ? 0 : -this.sideAt * tan * this.camera.aspect * back;
    const wantAt = running ? [x * 0.84, (p ? 4.3 : 3.7) + y * 0.6, p ? 7.4 : 6.5] : [side, 1.5, back];
    const wantLook = running ? [x * 0.88, 1.35 + y * 0.55, -9] : [side, p ? 1.5 - back * Math.tan(down) : 0.85, 0];
    const k = 1 - Math.exp(-dt * (running ? 9 : 5)), kz = 1 - Math.exp(-dt * 4.5);
    this.camera.position.x += (wantAt[0] - this.camera.position.x) * k;
    this.camera.position.y += (wantAt[1] - this.camera.position.y) * kz;
    this.camera.position.z += (wantAt[2] - this.camera.position.z) * kz;
    this.look.x += (wantLook[0] - this.look.x) * k;
    this.look.y += (wantLook[1] - this.look.y) * kz;
    this.look.z += (wantLook[2] - this.look.z) * kz;
    this.camera.lookAt(this.look);
    this.shake = Math.max(0, this.shake - dt * 2.4);
    if (this.shake > 0) {
      this.camera.position.x += (Math.random() - 0.5) * this.shake * 0.3;
      this.camera.position.y += (Math.random() - 0.5) * this.shake * 0.3;
    }
    // дорога плавно виляет
    bend.value.x = running ? Math.sin(distance / 170) * 0.00022 : 0;
    this.backdrop.position.x = this.camera.position.x;
    this.mountain.position.x = -40 - Math.sin(distance / 170) * 34;
    this.view.position.x = bend.value.x * 40000;
  }

  render() {
    this.renderer.render(this.scene, this.camera);
  }
}
