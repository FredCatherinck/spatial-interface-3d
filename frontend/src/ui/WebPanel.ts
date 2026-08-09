const DEFAULT_URL = 'https://example.com';

function normalizeUrl(input: string): string {
  const trimmed = input.trim();
  if (!trimmed) return DEFAULT_URL;
  if (/^https?:\/\//i.test(trimmed)) return trimmed;
  return `https://${trimmed}`;
}

export class WebPanel {
  private history: string[] = [];
  private historyIndex = -1;
  private readonly frame: HTMLIFrameElement;
  private readonly address: HTMLInputElement;

  constructor() {
    this.frame = document.getElementById('web-frame') as HTMLIFrameElement;
    this.address = document.getElementById('web-address') as HTMLInputElement;
    const goBtn = document.getElementById('web-go')!;
    const backBtn = document.getElementById('web-back')!;
    const forwardBtn = document.getElementById('web-forward')!;

    const navigateFromInput = () => this.navigate(this.address.value);
    goBtn.addEventListener('click', navigateFromInput);
    this.address.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') navigateFromInput();
    });
    backBtn.addEventListener('click', () => this.back());
    forwardBtn.addEventListener('click', () => this.forward());

    this.navigate(DEFAULT_URL, true);
  }

  navigate(url: string, isInitial = false): void {
    const target = normalizeUrl(url);
    this.frame.src = target;
    this.address.value = target;

    if (!isInitial) {
      this.history = this.history.slice(0, this.historyIndex + 1);
    }
    if (this.history[this.historyIndex] !== target) {
      this.history.push(target);
      this.historyIndex = this.history.length - 1;
    }
  }

  back(): void {
    if (this.historyIndex <= 0) return;
    this.historyIndex -= 1;
    const url = this.history[this.historyIndex];
    this.frame.src = url;
    this.address.value = url;
  }

  forward(): void {
    if (this.historyIndex >= this.history.length - 1) return;
    this.historyIndex += 1;
    const url = this.history[this.historyIndex];
    this.frame.src = url;
    this.address.value = url;
  }
}
