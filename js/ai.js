// AI Dish Finder: Teachable Machine image model running in the browser (TensorFlow.js)
import { AI_MODEL_URL, AI_THRESHOLD } from './config.js';
import { esc } from './common.js';

let libs = null;
const loadScript = (src) => new Promise((resolve, reject) => {
  const s = document.createElement('script');
  s.src = src; s.onload = resolve; s.onerror = reject;
  document.head.appendChild(s);
});

// Versions used by Teachable Machine's own export snippet
const TFJS = 'https://cdn.jsdelivr.net/npm/@tensorflow/tfjs@1.3.1/dist/tf.min.js';
const TMIMAGE = 'https://cdn.jsdelivr.net/npm/@teachablemachine/image@0.8/dist/teachablemachine-image.min.js';

export async function startFinder(container, dishes, onMatch) {
  container.innerHTML = '<div class="cam"><div class="label">Loading the AI model…</div></div>';
  const cam = container.querySelector('.cam');
  const label = container.querySelector('.label');

  const hasModel = await fetch(`${AI_MODEL_URL}metadata.json`).then((r) => r.ok).catch(() => false);
  if (!hasModel) {
    label.textContent = 'AI model not trained yet: export it from Teachable Machine into the ai-model folder (see README).';
    return () => {};
  }

  libs ??= loadScript(TFJS).then(() => loadScript(TMIMAGE));
  await libs;
  const model = await window.tmImage.load(`${AI_MODEL_URL}model.json`, `${AI_MODEL_URL}metadata.json`);

  const webcam = new window.tmImage.Webcam(320, 320, false);
  await webcam.setup({ facingMode: 'environment' });
  // iOS Safari needs inline playback for the camera preview
  webcam.webcam.setAttribute('playsinline', '');
  webcam.webcam.muted = true;
  await webcam.play();
  cam.prepend(webcam.canvas);

  let running = true;
  let shown = '';
  const loop = async () => {
    if (!running) return;
    webcam.update();
    const preds = await model.predict(webcam.canvas);
    const top = preds.reduce((a, b) => (b.probability > a.probability ? b : a));
    const dish = dishes.find((d) => d.aiLabel && d.aiLabel === top.className);
    const key = dish && top.probability >= AI_THRESHOLD ? dish.id : '';
    if (key !== shown) {
      shown = key;
      label.innerHTML = key
        ? `Looks like <b>${esc(dish.name)}</b> · ${Math.round(top.probability * 100)}% <button class="btn accent" style="margin-top:8px;padding:10px">Open its 3D card</button>`
        : 'Point the camera at a dish…';
      label.querySelector('button')?.addEventListener('click', () => onMatch(dish));
    }
    requestAnimationFrame(loop);
  };
  loop();

  return () => { running = false; try { webcam.stop(); } catch { /* already stopped */ } };
}
