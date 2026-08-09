import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

export class Viewport {
  readonly scene: THREE.Scene;
  readonly camera: THREE.PerspectiveCamera;
  readonly renderer: THREE.WebGLRenderer;
  readonly controls: OrbitControls;
  private readonly canvas: HTMLCanvasElement;
  private readonly onTick: ((dt: number) => void)[] = [];
  private lastTime = performance.now();

  constructor(canvas: HTMLCanvasElement) {
    this.canvas = canvas;

    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0x05070d);
    this.scene.fog = new THREE.Fog(0x05070d, 18, 42);

    this.camera = new THREE.PerspectiveCamera(50, 1, 0.05, 1000);
    this.camera.position.set(3.2, 2.4, 4.2);

    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    this.renderer.shadowMap.enabled = true;

    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.08;
    this.controls.target.set(0, 0.8, 0);

    this.setupLights();
    this.setupGrid();

    window.addEventListener('resize', () => this.handleResize());
    this.handleResize();

    this.renderer.setAnimationLoop(() => this.tick());
  }

  private setupLights(): void {
    const hemi = new THREE.HemisphereLight(0x4ce0ff, 0x0b0f1a, 0.6);
    this.scene.add(hemi);

    const key = new THREE.DirectionalLight(0xffffff, 1.4);
    key.position.set(5, 8, 4);
    key.castShadow = true;
    key.shadow.mapSize.set(1024, 1024);
    this.scene.add(key);

    const rim = new THREE.PointLight(0x7c5cff, 6, 20);
    rim.position.set(-4, 3, -3);
    this.scene.add(rim);
  }

  private setupGrid(): void {
    const grid = new THREE.GridHelper(20, 40, 0x1f2b45, 0x121828);
    (grid.material as THREE.Material).transparent = true;
    (grid.material as THREE.Material).opacity = 0.6;
    this.scene.add(grid);

    const floor = new THREE.Mesh(
      new THREE.CircleGeometry(20, 48),
      new THREE.MeshStandardMaterial({ color: 0x080b12, roughness: 1, metalness: 0 })
    );
    floor.rotation.x = -Math.PI / 2;
    floor.receiveShadow = true;
    this.scene.add(floor);
  }

  addTickListener(fn: (dt: number) => void): void {
    this.onTick.push(fn);
  }

  private tick(): void {
    const now = performance.now();
    const dt = (now - this.lastTime) / 1000;
    this.lastTime = now;

    this.controls.update();
    for (const fn of this.onTick) fn(dt);
    this.renderer.render(this.scene, this.camera);
  }

  private handleResize(): void {
    const parent = this.canvas.parentElement!;
    const width = parent.clientWidth;
    const height = parent.clientHeight;
    this.camera.aspect = width / Math.max(height, 1);
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(width, height, false);
  }
}
