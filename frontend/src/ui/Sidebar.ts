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
}
