export interface CursorPosition {
  x: number; // normalized 0..1, 0 = left
  y: number; // normalized 0..1, 0 = top
}

export class GestureCursor {
  private readonly el: HTMLElement;
  private readonly stage: HTMLElement;

  constructor(el: HTMLElement, stage: HTMLElement) {
    this.el = el;
    this.stage = stage;
  }

  show(): void {
    this.el.classList.remove('hidden');
  }

  hide(): void {
    this.el.classList.add('hidden');
  }

  setPinching(pinching: boolean): void {
    this.el.classList.toggle('pinch', pinching);
  }

  setPosition(pos: CursorPosition): void {
    const rect = this.stage.getBoundingClientRect();
    const mirroredX = 1 - pos.x;
    this.el.style.left = `${mirroredX * rect.width}px`;
    this.el.style.top = `${pos.y * rect.height}px`;
  }
}
