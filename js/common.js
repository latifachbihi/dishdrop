// Small helpers shared by every page
import { APP } from './config.js';

export const $ = (sel, root = document) => root.querySelector(sel);
export const money = (n) => `${Number(n).toFixed(2).replace('.', ',')} ${APP.currency}`;
export const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const initials = (name) => name.split(/\s+/).slice(0, 2).map((w) => w[0]).join('').toUpperCase();

export function toast(text, ms = 2600) {
  const el = document.createElement('div');
  el.className = 'toast';
  el.textContent = text;
  document.body.appendChild(el);
  setTimeout(() => el.remove(), ms);
}

export function footer() {
  const f = document.createElement('footer');
  f.className = 'notice';
  f.textContent = APP.notice;
  document.body.appendChild(f);
}

export function timeAgo(ms) {
  const s = Math.max(0, Math.round((Date.now() - ms) / 1000));
  if (s < 60) return `${s}s ago`;
  if (s < 3600) return `${Math.floor(s / 60)} min ago`;
  return `${Math.floor(s / 3600)} h ago`;
}

export function modeBadge(mode) {
  const el = document.createElement('span');
  el.className = 'chip';
  el.style.background = mode === 'firebase' ? 'var(--good)' : 'var(--warn)';
  el.style.color = '#fff';
  el.textContent = mode === 'firebase' ? 'Live · Firebase' : 'Local demo mode';
  el.title = mode === 'firebase' ? 'Data shared across all devices' : 'Data stays in this browser. Add your Firebase config in js/config.js to sync devices.';
  return el;
}
