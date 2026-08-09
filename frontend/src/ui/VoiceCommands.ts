import * as THREE from 'three';
import { wsClient } from '../core/wsClient';
import { AppState } from '../core/AppState';
import type { WebPanel } from './WebPanel';

interface VoiceCommandPayload {
  command: string;
  raw_text: string;
  confidence: number;
}

export interface VoiceCommandDeps {
  getSelected: () => THREE.Object3D | null;
  deselect: () => void;
  webPanel: WebPanel;
}

const ROTATE_STEP_DEG = 45;
const SCALE_STEP = 1.2;

export function initVoiceCommands(deps: VoiceCommandDeps): void {
  wsClient.on('voice_command', (payload: VoiceCommandPayload) => {
    switch (payload.command) {
      case 'abrir_navegador':
        AppState.setMode('web', 'voice');
        break;

      case 'abrir_modelo_3d':
        AppState.setMode('3d', 'voice');
        break;

      case 'girar_objeto': {
        const obj = deps.getSelected();
        if (obj && AppState.mode === '3d') {
          obj.rotation.y += THREE.MathUtils.degToRad(ROTATE_STEP_DEG);
        }
        break;
      }

      case 'aumentar_modelo': {
        const obj = deps.getSelected();
        if (obj && AppState.mode === '3d') {
          obj.scale.multiplyScalar(SCALE_STEP);
        }
        break;
      }

      case 'fechar_janela':
        if (AppState.mode === '3d') {
          deps.deselect();
        }
        break;

      case 'voltar':
        if (AppState.mode === 'web') {
          deps.webPanel.back();
        } else {
          AppState.setMode('3d', 'voice');
        }
        break;
    }
  });
}
