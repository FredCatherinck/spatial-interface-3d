import * as THREE from 'three';
import { TransformControls } from 'three/examples/jsm/controls/TransformControls.js';
import type { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { AppState, type TransformMode } from '../core/AppState';

export class TransformGizmo {
  readonly controls: TransformControls;

  constructor(
    camera: THREE.Camera,
    domElement: HTMLElement,
    scene: THREE.Scene,
    orbitControls: OrbitControls
  ) {
    this.controls = new TransformControls(camera, domElement);
    this.controls.setMode(AppState.transformMode);
    this.controls.setSize(0.9);
    scene.add(this.controls.getHelper());

    this.controls.addEventListener('dragging-changed', (event) => {
      orbitControls.enabled = !event.value;
    });

    AppState.onTransformModeChange.on((mode) => this.controls.setMode(mode));

    domElement.ownerDocument.addEventListener('keydown', (event) => {
      if (event.target instanceof HTMLInputElement) return;
      const map: Record<string, TransformMode> = { w: 'translate', e: 'rotate', r: 'scale' };
      const mode = map[event.key.toLowerCase()];
      if (mode) AppState.setTransformMode(mode);
    });
  }

  attach(object: THREE.Object3D): void {
    this.controls.attach(object);
  }

  detach(): void {
    this.controls.detach();
  }
}
