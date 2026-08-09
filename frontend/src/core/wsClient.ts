export type WsEventType = 'gesture' | 'voice_command' | 'voice_partial' | 'state' | 'error' | 'hello';

export interface WsEnvelope<T = unknown> {
  type: WsEventType;
  ts: number;
  payload: T;
}

type Handler = (payload: any) => void;

const WS_URL = `ws://${location.hostname || 'localhost'}:8000/ws/events`;
const RECONNECT_BASE_MS = 800;
const RECONNECT_MAX_MS = 8000;

class WsClient {
  private socket: WebSocket | null = null;
  private handlers = new Map<WsEventType, Handler[]>();
  private connectedHandlers: ((connected: boolean) => void)[] = [];
  private reconnectDelay = RECONNECT_BASE_MS;
  private shouldReconnect = true;

  connect(): void {
    this.shouldReconnect = true;
    this.open();
  }

  disconnect(): void {
    this.shouldReconnect = false;
    this.socket?.close();
  }

  on(type: WsEventType, handler: Handler): () => void {
    const list = this.handlers.get(type) ?? [];
    list.push(handler);
    this.handlers.set(type, list);
    return () => {
      this.handlers.set(
        type,
        (this.handlers.get(type) ?? []).filter((h) => h !== handler)
      );
    };
  }

  onConnectionChange(handler: (connected: boolean) => void): () => void {
    this.connectedHandlers.push(handler);
    return () => {
      this.connectedHandlers = this.connectedHandlers.filter((h) => h !== handler);
    };
  }

  send(type: string, payload: unknown): void {
    if (this.socket?.readyState !== WebSocket.OPEN) return;
    this.socket.send(JSON.stringify({ type, payload }));
  }

  private open(): void {
    try {
      this.socket = new WebSocket(WS_URL);
    } catch {
      this.scheduleReconnect();
      return;
    }

    this.socket.addEventListener('open', () => {
      this.reconnectDelay = RECONNECT_BASE_MS;
      this.connectedHandlers.forEach((h) => h(true));
    });

    this.socket.addEventListener('close', () => {
      this.connectedHandlers.forEach((h) => h(false));
      this.scheduleReconnect();
    });

    this.socket.addEventListener('error', () => {
      this.socket?.close();
    });

    this.socket.addEventListener('message', (event) => {
      let envelope: WsEnvelope;
      try {
        envelope = JSON.parse(event.data);
      } catch {
        return;
      }
      const list = this.handlers.get(envelope.type) ?? [];
      for (const handler of list) handler(envelope.payload);
    });
  }

  private scheduleReconnect(): void {
    if (!this.shouldReconnect) return;
    setTimeout(() => {
      if (this.shouldReconnect) this.open();
    }, this.reconnectDelay);
    this.reconnectDelay = Math.min(this.reconnectDelay * 1.6, RECONNECT_MAX_MS);
  }
}

export const wsClient = new WsClient();
