export type Mode = '3d' | 'web' | 'system';
export type TransformMode = 'translate' | 'rotate' | 'scale';

type Listener<T> = (value: T) => void;

class EventBus<T> {
  private listeners: Listener<T>[] = [];

  on(listener: Listener<T>): () => void {
    this.listeners.push(listener);
    return () => {
      this.listeners = this.listeners.filter((l) => l !== listener);
    };
  }

  emit(value: T): void {
    for (const listener of this.listeners) listener(value);
  }
}

class AppStateStore {
  mode: Mode = '3d';
  transformMode: TransformMode = 'translate';
  gestureEnabled = true;
  voiceEnabled = true;
  handPresent = false;

  readonly onModeChange = new EventBus<Mode>();
  readonly onTransformModeChange = new EventBus<TransformMode>();
  readonly onHandPresenceChange = new EventBus<boolean>();

  setMode(mode: Mode, _source: 'ui' | 'gesture' | 'voice' | 'remote' = 'ui'): void {
    if (this.mode === mode) return;
    this.mode = mode;
    this.onModeChange.emit(mode);
  }

  setTransformMode(mode: TransformMode): void {
    if (this.transformMode === mode) return;
    this.transformMode = mode;
    this.onTransformModeChange.emit(mode);
  }

  setHandPresent(present: boolean): void {
    if (this.handPresent === present) return;
    this.handPresent = present;
    this.onHandPresenceChange.emit(present);
  }
}

export const AppState = new AppStateStore();
