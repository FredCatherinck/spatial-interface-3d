import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

const loader = new GLTFLoader();

function frameObject(root: THREE.Object3D): void {
  const box = new THREE.Box3().setFromObject(root);
  const size = box.getSize(new THREE.Vector3());
  const center = box.getCenter(new THREE.Vector3());

  const maxDim = Math.max(size.x, size.y, size.z) || 1;
  const scale = 2.2 / maxDim;
  root.scale.setScalar(scale);

  root.position.sub(center.multiplyScalar(scale));
  root.position.y += (size.y * scale) / 2;

  root.traverse((child) => {
    if ((child as THREE.Mesh).isMesh) {
      child.castShadow = true;
      child.receiveShadow = true;
    }
  });
}

export function loadModelFromUrl(url: string): Promise<THREE.Object3D> {
  return new Promise((resolve, reject) => {
    loader.load(
      url,
      (gltf) => {
        frameObject(gltf.scene);
        resolve(gltf.scene);
      },
      undefined,
      (error) => reject(error)
    );
  });
}

export function loadModelFromFile(file: File): Promise<THREE.Object3D> {
  const url = URL.createObjectURL(file);
  return loadModelFromUrl(url).finally(() => URL.revokeObjectURL(url));
}

export function createPlaceholderObject(): THREE.Object3D {
  const group = new THREE.Group();
  const material = new THREE.MeshStandardMaterial({
    color: 0x4ce0ff,
    metalness: 0.4,
    roughness: 0.25,
    emissive: 0x0a2a33,
    emissiveIntensity: 0.4
  });
  const mesh = new THREE.Mesh(new THREE.TorusKnotGeometry(0.6, 0.2, 128, 32), material);
  mesh.position.y = 1.1;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  group.add(mesh);
  group.name = 'Placeholder';
  return group;
}
