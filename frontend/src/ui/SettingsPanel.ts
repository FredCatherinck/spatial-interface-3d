interface Settings {
  camera_index: number;
  gesture_enabled: boolean;
  voice_enabled: boolean;
  theme: string;
  last_model_path: string | null;
}

function apiBase(): string {
  const host = location.hostname || 'localhost';
  return `http://${host}:8000/api`;
}

export function initSettingsPanel(): void {
  const form = document.getElementById('settings-form') as HTMLFormElement;
  const cameraIndexInput = document.getElementById('setting-camera-index') as HTMLInputElement;
  const gestureInput = document.getElementById('setting-gesture-enabled') as HTMLInputElement;
  const voiceInput = document.getElementById('setting-voice-enabled') as HTMLInputElement;

  fetch(`${apiBase()}/settings`)
    .then((res) => (res.ok ? res.json() : Promise.reject(res.status)))
    .then((settings: Settings) => {
      cameraIndexInput.value = String(settings.camera_index);
      gestureInput.checked = settings.gesture_enabled;
      voiceInput.checked = settings.voice_enabled;
    })
    .catch(() => {
      /* backend not up yet — form keeps its defaults */
    });

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const body: Partial<Settings> = {
      camera_index: Number(cameraIndexInput.value),
      gesture_enabled: gestureInput.checked,
      voice_enabled: voiceInput.checked
    };
    fetch(`${apiBase()}/settings`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    }).catch(() => {
      /* surfaced via connection status dot elsewhere */
    });
  });
}
