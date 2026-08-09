import * as THREE from 'three';
import { Viewport } from './three/Viewport';
import { loadModelFromFile, createPlaceholderObject } from './three/ModelLoader';
import { TransformGizmo } from './three/TransformGizmo';
import { GestureCursor } from './three/GestureCursor';
import { GestureObjectController } from './three/GestureObjectController';
import { AppState } from './core/AppState';
import { wsClient } from './core/wsClient';
import { initSidebar } from './ui/Sidebar';
import { WebPanel } from './ui/WebPanel';
import { initCameraOverlay } from './ui/CameraOverlay';
import { initSettingsPanel } from './ui/SettingsPanel';
import { initVoiceCommands } from './ui/VoiceCommands';

function main(): void {
  initSidebar();
  const webPanel = new WebPanel();
  initCameraOverlay();
  initSettingsPanel();

  const canvas = document.getElementById('viewport-canvas') as HTMLCanvasElement;
  const stage = document.getElementById('stage') as HTMLElement;
  const viewport = new Viewport(canvas);

  const gizmo = new TransformGizmo(viewport.camera, viewport.renderer.domElement, viewport.scene, viewport.controls);

  const cursorEl = document.getElementById('gesture-cursor') as HTMLElement;
  const gestureCursor = new GestureCursor(cursorEl, stage);
  const gestureController = new GestureObjectController(gestureCursor);

  let currentModel: THREE.Object3D = createPlaceholderObject();
  viewport.scene.add(currentModel);

  const selectableRoots: THREE.Object3D[] = [currentModel];
  let selected: THREE.Object3D | null = null;

  function select(object: THREE.Object3D | null): void {
    selected = object;
    if (object) {
      gizmo.attach(object);
    } else {
      gizmo.detach();
    }
    gestureController.setSelected(object);
  }

  select(currentModel);

  initVoiceCommands({
    getSelected: () => selected,
    deselect: () => select(null),
    webPanel
  });

  const raycaster = new THREE.Raycaster();
  const pointer = new THREE.Vector2();

  canvas.addEventListener('pointerdown', (event) => {
    if (AppState.mode !== '3d') return;
    const rect = canvas.getBoundingClientRect();
    pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
    pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(pointer, viewport.camera);

    const targets = selectableRoots.flatMap((root) => root.children.length ? root.children : [root]);
    const hits = raycaster.intersectObjects(targets, true);
    if (hits.length > 0) {
      let obj: THREE.Object3D | null = hits[0].object;
      while (obj && obj.parent && obj.parent !== viewport.scene) obj = obj.parent;
      select(obj);
    }
  });

  const glbInput = document.getElementById('glb-input') as HTMLInputElement;
  glbInput.addEventListener('change', async () => {
    const file = glbInput.files?.[0];
    if (!file) return;

    try {
      const model = await loadModelFromFile(file);
      viewport.scene.remove(currentModel);
      selectableRoots.length = 0;
      currentModel = model;
      selectableRoots.push(currentModel);
      viewport.scene.add(currentModel);
      select(currentModel);
    } catch (err) {
      console.error('Falha ao importar modelo GLB', err);
    } finally {
      glbInput.value = '';
    }
  });

  viewport.addTickListener(() => {
    if (currentModel.name === 'Placeholder') {
      currentModel.rotation.y += 0.003;
    }
  });

  wsClient.connect();
}

main();
