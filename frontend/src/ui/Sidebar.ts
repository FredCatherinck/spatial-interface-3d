import { AppState, type Mode, type TransformMode } from '../core/AppState';
import { wsClient } from '../core/wsClient';

export function initSidebar(): void {
  const modeButtons = Array.from(document.querySelectorAll<HTMLButtonElement>('.mode-btn'));
  modeButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      AppState.setMode(btn.dataset.mode as Mode, 'ui');
    });
  });
  AppState.onModeChange.on((mode) => {
    modeButtons.forEach((btn) => btn.classList.toggle('active', btn.dataset.mode === mode));
    document.querySelectorAll('.mode-panel').forEach((panel) => {
      panel.classList.toggle('active', panel.id === `panel-${mode}`);
    });
    wsClient.send('set_mode', { mode });
  });

  const tfButtons = Array.from(document.querySelectorAll<HTMLButtonElement>('.tf-btn'));
  tfButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      AppState.setTransformMode(btn.dataset.tf as TransformMode);
    });
  });
  AppState.onTransformModeChange.on((mode) => {
    tfButtons.forEach((btn) => btn.classList.toggle('active', btn.dataset.tf === mode));
  });

  const connDot = document.getElementById('conn-dot')!;
  const connLabel = document.getElementById('conn-label')!;
  wsClient.onConnectionChange((connected) => {
    connDot.classList.toggle('online', connected);
    connLabel.textContent = connected ? 'backend conectado' : 'backend offline';
  });

  const handDot = document.getElementById('hand-dot')!;
  const handLabel = document.getElementById('hand-label')!;
  AppState.onHandPresenceChange.on((present) => {
    handDot.classList.toggle('active', present);
    handLabel.textContent = present ? 'mão detectada' : 'nenhuma mão detectada';
  });

  const voiceDot = document.getElementById('voice-dot')!;
  const voiceLabel = document.getElementById('voice-label')!;
  let voiceFlashTimeout: number | undefined;

  function flashVoice(text: string): void {
    window.clearTimeout(voiceFlashTimeout);
    voiceDot.classList.add('online', 'active');
    voiceLabel.textContent = text;
    voiceFlashTimeout = window.setTimeout(() => {
      voiceDot.classList.remove('active');
      voiceLabel.textContent = 'ouvindo comandos de voz';
    }, 2500);
  }

  wsClient.onConnectionChange((connected) => {
    if (connected) {
      voiceDot.classList.add('online');
      voiceLabel.textContent = 'ouvindo comandos de voz';
    } else {
      voiceDot.classList.remove('online', 'active');
      voiceLabel.textContent = 'voz desligada';
    }
  });

  wsClient.on('voice_partial', (payload: { text: string; final: boolean }) => {
    flashVoice(payload.final ? `não reconheci: "${payload.text}"` : `ouvindo: "${payload.text}"`);
  });

  wsClient.on('voice_command', (payload: { raw_text: string }) => {
    flashVoice(`comando: "${payload.raw_text}"`);
  });

  wsClient.on('error', (payload: { source: string; message: string }) => {
    if (payload.source === 'voice') {
      window.clearTimeout(voiceFlashTimeout);
      voiceDot.classList.remove('online', 'active');
      voiceLabel.textContent = payload.message;
    }
  });
}
