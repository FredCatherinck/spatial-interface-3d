# Spatial Interface 3D

Interface espacial para Windows: controle o computador com gestos (câmera), voz, mouse e teclado. Editor de modelos 3D (GLB/GLTF), modo de navegação web e comandos de voz locais.

**Fase 1 (atual)**: protótipo web — backend Python (FastAPI) + frontend Three.js no navegador, sem dependência de Rust/Tauri. Uma futura Fase 2 empacota isso como app nativo Windows (Tauri + WebView2).

## Stack

- **Frontend**: Vite + TypeScript + Three.js (viewport 3D, GLTFLoader, TransformControls)
- **Backend**: FastAPI + WebSocket + MJPEG, OpenCV + MediaPipe Tasks (gestos), Vosk (voz, planejado), SQLite (configurações)

## Estrutura

```
frontend/   app web (Vite + Three.js)
backend/    servidor Python (FastAPI + visão computacional + voz)
shared/     documentação do protocolo WebSocket
```

## Rodando localmente

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Abre em `http://localhost:5173`.

### Backend

Requer Python 3.11 (MediaPipe tem melhor suporte de wheels nessa versão).

```bash
cd backend
py -3.11 -m venv .venv
./.venv/Scripts/pip install -r requirements.txt
```

Baixe o modelo de detecção de mãos do MediaPipe (não incluso no repo) para `backend/data/hand_landmarker.task`:

```
https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
```

Depois rode o servidor:

```bash
./.venv/Scripts/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Abre em `http://localhost:8000` (REST + WebSocket `/ws/events` + MJPEG `/stream/camera`).

## Gestos suportados (Modo Edição 3D)

| Gesto | Ação |
|---|---|
| Pinça (polegar + indicador) | Move o objeto selecionado |
| Mão aberta, girar o pulso | Rotaciona o objeto |
| Mão fechada, aproximar/afastar da câmera | Escala o objeto |
| Apontar (só indicador esticado) | Reservado |

## Status

- [x] Milestone 1 — viewport 3D, import de GLB, seleção e transformação por mouse
- [x] Milestone 2 — backend FastAPI, configurações em SQLite, WebSocket
- [x] Milestone 3 — stream MJPEG da câmera com landmarks da mão (MediaPipe)
- [x] Milestone 4 — gestos controlando o objeto 3D selecionado
- [ ] Milestone 5 — comandos de voz (Vosk)
- [ ] Milestone 6 — modo Web (iframe + navegação)
- [ ] Milestone 7 — polimento visual
