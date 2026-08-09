export function initCameraOverlay(): void {
  const img = document.getElementById('camera-feed') as HTMLImageElement;
  const host = location.hostname || 'localhost';
  img.src = `http://${host}:8000/stream/camera`;
  img.addEventListener('error', () => {
    img.alt = 'Câmera indisponível (backend offline ou sem dispositivo)';
  });
}
