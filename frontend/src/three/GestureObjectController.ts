import * as THREE from 'three';
import { wsClient } from '../core/wsClient';
import { AppState } from '../core/AppState';
import { GestureCursor } from './GestureCursor';

interface GesturePayload {
  hand: 'left' | 'right';
  present: boolean;
  gesture: 'none' | 'point' | 'pinch' | 'open' | 'closed';
  cursor: { x: number; y: number };
  pinch_strength: number;
  rotation: { delta_deg: number; axis: 'x' | 'y' | 'z' };
  confidence: number;
  hand_size: number;
}

const MOVE_SPEED = 2.5;
const SCALE_MIN = 0.15;
const SCALE_MAX = 4;

export class GestureObjectController {
  private selected: THREE.Object3D | null = null;
  private lastPinchCursor: { x: number; y: number } | null = null;
  private lastClosedHandSize: number | null = null;

  constructor(private readonly cursor: GestureCursor) {
    wsClient.on('gesture', (payload: GesturePayload) => this.handleGesture(payload));
  }

  setSelected(object: THREE.Object3D | null): void {
    this.selected = object;
  }

  private handleGesture(payload: GesturePayload): void {
    AppState.setHandPresent(payload.present);

    if (!payload.present) {
      this.cursor.hide();
      this.lastPinchCursor = null;
      this.lastClosedHandSize = null;
      return;
    }

    this.cursor.show();
    this.cursor.setPosition(payload.cursor);
    this.cursor.setPinching(payload.gesture === 'pinch');

    if (AppState.mode !== '3d' || !this.selected) return;

    if (payload.gesture === 'pinch') {
      if (this.lastPinchCursor) {
        const dx = payload.cursor.x - this.lastPinchCursor.x;
        const dy = payload.cursor.y - this.lastPinchCursor.y;
        this.selected.position.x -= dx * MOVE_SPEED;
        this.selected.position.y -= dy * MOVE_SPEED;
      }
      this.lastPinchCursor = { ...payload.cursor };
    } else {
      this.lastPinchCursor = null;
    }

    if (payload.gesture === 'open' && payload.rotation.delta_deg !== 0) {
      const rad = THREE.MathUtils.degToRad(payload.rotation.delta_deg);
      this.selected.rotation[payload.rotation.axis] += rad;
    }

    if (payload.gesture === 'closed') {
      if (this.lastClosedHandSize && this.lastClosedHandSize > 0) {
        const ratio = THREE.MathUtils.clamp(payload.hand_size / this.lastClosedHandSize, 0.9, 1.1);
        const nextScale = this.selected.scale.x * ratio;
        if (nextScale >= SCALE_MIN && nextScale <= SCALE_MAX) {
          this.selected.scale.multiplyScalar(ratio);
        }
      }
      this.lastClosedHandSize = payload.hand_size;
    } else {
      this.lastClosedHandSize = null;
    }
  }
}
