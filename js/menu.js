// Customer menu: browse, 3D, AR on the table, cart, order, live status, AI Dish Finder
import { APP } from './config.js';
import { CATEGORIES } from './menu-data.js';
import { getStore } from './store.js';
import { $, money, esc, initials, toast, footer } from './common.js';
import { startFinder } from './ai.js';

const params = new URLSearchParams(location.search);
let table = Number(params.get('table')) || null;
const supportsQuickLook = document.createElement('a').relList?.supports?.('ar') ?? false;

let store;
let dishes = [];
const cart = new Map(); // dishId -> qty
let stopCamera = null;

/* ---------- 3D files: hide the 3D/AR parts of a dish until its model is uploaded ---------- */
const modelExists = new Map(); // url -> Promise<boolean>
function checkModel(url) {
  if (!modelExists.has(url)) {
    modelExists.set(url, fetch(url, { method: 'HEAD' }).then((r) => r.ok).catch(() => false));
  }
  return modelExists.get(url);
}
async function withExistingModels(list) {
  return Promise.all(list.map(async (d) => {
    if (!d.glb) return d;
    const ok = await checkModel(d.glb);
    return ok ? d : { ...d, glb: '', usdz: '' };
  }));
}

/* ---------- Boot ---------- */
(async function init() {
  $('#brand-name').textContent = APP.name;
  $('#brand-tagline').textContent = APP.tagline;
  if (table) { $('#table-chip').textContent = `Table ${table}`; $('#table-chip').classList.remove('hidden'); }
  document.title = `${APP.name} · AR Menu`;
  footer();

  store = await getStore();
  if (store.mode === 'local') $('footer.notice').textContent += ' · local demo mode';
  store.subscribeDishes(async (list) => { dishes = await withExistingModels(list); renderMenu(); renderCartBar(); });

  const lastOrder = sessionStorage.getItem('dishdrop.order');
  if (lastOrder) trackOrder(lastOrder);

  $('#btn-ai').addEventListener('click', openFinder);
  $('#cartbar').addEventListener('click', openCart);
})();

/* ---------- Menu ---------- */
function renderMenu() {
  const cats = CATEGORIES.filter((c) => dishes.some((d) => d.category === c));
  dishes.forEach((d) => { if (!cats.includes(d.category)) cats.push(d.category); });

  $('#tabs').innerHTML = cats.map((c, i) => `<button class="tab${i === 0 ? ' active' : ''}" data-cat="${esc(c)}">${esc(c)}</button>`).join('');
  $('#tabs').querySelectorAll('.tab').forEach((t) => t.addEventListener('click', () => {
    $('#tabs .active')?.classList.remove('active');
    t.classList.add('active');
    document.getElementById(`cat-${slug(t.dataset.cat)}`)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }));

  $('#menu').innerHTML = cats.map((c) => `
    <section id="cat-${slug(c)}" style="scroll-margin-top:130px">
      <h2 class="section-title">${esc(c)}</h2>
      <div class="grid">${dishes.filter((d) => d.category === c).map(cardHtml).join('')}</div>
    </section>`).join('');

  $('#menu').querySelectorAll('.card').forEach((el) => el.addEventListener('click', () => {
    const dish = dishes.find((d) => d.id === el.dataset.id);
    if (dish?.available !== false) openDish(dish); else toast('Sorry, this one is sold out today');
  }));
}

function cardHtml(d) {
  const thumb = d.glb
    ? `<model-viewer src="${esc(d.glb)}" alt="${esc(d.name)}" loading="lazy" auto-rotate rotation-per-second="20deg" interaction-prompt="none" disable-zoom disable-pan disable-tap camera-orbit="0deg 70deg auto" shadow-intensity="0.8"></model-viewer>`
    : `<span class="initials">${esc(initials(d.name))}</span>`;
  return `
    <button class="card${d.available === false ? ' soldout' : ''}" data-id="${esc(d.id)}">
      <div class="thumb">${thumb}</div>
      ${d.glb ? '<span class="badge">3D · AR</span>' : ''}
      ${d.chef ? '<span class="badge chef">Chef\'s pick</span>' : ''}
      <div class="info"><div class="name">${esc(d.name)}</div><div class="price">${money(d.price)}</div></div>
    </button>`;
}

const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-');

/* ---------- Sheets ---------- */
function openSheet(html, onClose) {
  $('#overlay').innerHTML = `<div class="backdrop"></div><div class="sheet" role="dialog"><div class="grab"></div>${html}</div>`;
  const close = () => { $('#overlay').innerHTML = ''; onClose?.(); };
  $('#overlay .backdrop').addEventListener('click', close);
  return { root: $('#overlay .sheet'), close };
}

function openDish(d) {
  let qty = 1;
  const viewer = d.glb
    ? `<model-viewer id="mv" src="${esc(d.glb)}" ios-src="${esc(d.usdz)}" alt="${esc(d.name)}" ar ar-modes="webxr scene-viewer quick-look" ar-scale="fixed" camera-controls auto-rotate shadow-intensity="1" camera-orbit="0deg 65deg auto" touch-action="pan-y"></model-viewer>`
    : `<div class="no3d"><span class="initials" style="font-family:var(--head);font-size:56px;color:var(--coffee-2)">${esc(initials(d.name))}</span></div>`;

  let arButton = '';
  if (d.usdz && supportsQuickLook) {
    const hash = new URLSearchParams({
      callToAction: 'Order now',
      checkoutTitle: d.name,
      checkoutSubtitle: `${APP.name}${table ? ` · Table ${table}` : ''}`,
      price: money(d.price),
    }).toString().replace(/\+/g, '%20');
    // Safari opens AR Quick Look when an <a rel="ar"> contains a single <img>
    arButton = `<a id="ar-link" class="ar-link" rel="ar" href="${esc(d.usdz)}#${hash}"><img src="images/ar-button.svg" alt="View on my table" style="width:100%;height:auto"></a>`;
  } else if (d.glb) {
    arButton = '<button id="ar-btn" class="btn accent">View on my table</button>';
  }

  const { root, close } = openSheet(`
    ${viewer}
    <h2>${esc(d.name)}</h2>
    <p class="desc">${esc(d.description)}</p>
    <div class="row">
      <span class="head" style="font-size:24px;color:var(--coffee)">${money(d.price)}</span>
      <span class="qty"><button data-q="-1">−</button><b id="q">1</b><button data-q="1">+</button></span>
    </div>
    <div class="stack">
      ${arButton}
      <button id="add" class="btn primary">Add to order · ${money(d.price)}</button>
    </div>`);

  root.querySelectorAll('[data-q]').forEach((b) => b.addEventListener('click', () => {
    qty = Math.max(1, qty + Number(b.dataset.q));
    $('#q', root).textContent = qty;
    $('#add', root).textContent = `Add to order · ${money(d.price * qty)}`;
  }));
  $('#add', root).addEventListener('click', () => { addToCart(d.id, qty); close(); toast(`${qty} × ${d.name} added`); });

  // "Order now" banner tapped inside AR Quick Look
  $('#ar-link', root)?.addEventListener('message', (e) => {
    if (e.data === '_apple_ar_quicklook_button_tapped') {
      addToCart(d.id, 1);
      close();
      openCart();
      toast(`${d.name} added from AR`);
    }
  });
  $('#ar-btn', root)?.addEventListener('click', () => {
    const mv = $('#mv', root);
    if (mv?.canActivateAR) mv.activateAR();
    else toast('AR needs Safari on iPhone or Chrome on Android. Rotate the 3D dish here instead.');
  });
}

/* ---------- Cart ---------- */
function addToCart(id, qty) {
  cart.set(id, (cart.get(id) || 0) + qty);
  renderCartBar();
}

function cartItems() {
  return [...cart.entries()].map(([id, qty]) => {
    const d = dishes.find((x) => x.id === id);
    return d ? { dishId: id, name: d.name, price: d.price, qty } : null;
  }).filter(Boolean);
}

function renderCartBar() {
  const items = cartItems();
  const bar = $('#cartbar');
  if (!items.length) { bar.classList.add('hidden'); return; }
  const count = items.reduce((s, i) => s + i.qty, 0);
  const total = items.reduce((s, i) => s + i.qty * i.price, 0);
  bar.innerHTML = `<span>View order · ${count} item${count > 1 ? 's' : ''}</span><span>${money(total)}</span>`;
  bar.classList.remove('hidden');
}

function openCart() {
  const items = cartItems();
  if (!items.length) return;
  const total = items.reduce((s, i) => s + i.qty * i.price, 0);
  const tableField = table
    ? `<p class="muted">Serving <b>Table ${table}</b></p>`
    : `<label class="row" style="margin-top:12px"><span>Your table</span>
         <select id="table-select" style="padding:10px;border-radius:10px;border:1px solid var(--line)">
           ${Array.from({ length: APP.tables }, (_, i) => `<option value="${i + 1}">Table ${i + 1}</option>`).join('')}
         </select></label>`;

  const { root, close } = openSheet(`
    <h2>Your order</h2>
    ${items.map((i) => `
      <div class="cart-line">
        <span>${esc(i.name)}<br><small class="muted">${money(i.price)}</small></span>
        <span class="qty"><button data-id="${esc(i.dishId)}" data-q="-1">−</button><b>${i.qty}</b><button data-id="${esc(i.dishId)}" data-q="1">+</button></span>
        <b>${money(i.price * i.qty)}</b>
      </div>`).join('')}
    <div class="row" style="margin-top:14px"><span class="head" style="font-size:20px">Total</span><span class="head" style="font-size:24px">${money(total)}</span></div>
    ${tableField}
    <div class="stack"><button id="send" class="btn accent">Send order to the kitchen</button></div>`);

  root.querySelectorAll('[data-q]').forEach((b) => b.addEventListener('click', () => {
    const next = (cart.get(b.dataset.id) || 0) + Number(b.dataset.q);
    if (next <= 0) cart.delete(b.dataset.id); else cart.set(b.dataset.id, next);
    renderCartBar();
    close();
    if (cart.size) openCart();
  }));

  $('#send', root).addEventListener('click', async (e) => {
    e.target.disabled = true;
    e.target.textContent = 'Sending…';
    try {
      const t = table || Number($('#table-select', root).value);
      const id = await store.addOrder({ table: t, items, total });
      sessionStorage.setItem('dishdrop.order', id);
      cart.clear();
      renderCartBar();
      close();
      trackOrder(id);
      toast('Order sent to the kitchen');
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (err) {
      console.error(err);
      e.target.disabled = false;
      e.target.textContent = 'Send order to the kitchen';
      toast('Could not send the order. Check the connection and try again.');
    }
  });
}

/* ---------- Live order status ---------- */
function trackOrder(id) {
  const steps = [['new', 'Received'], ['preparing', 'Preparing'], ['served', 'Served']];
  store.subscribeOrder(id, (o) => {
    const idx = steps.findIndex(([k]) => k === o.status);
    $('#tracker').innerHTML = `
      <div class="tracker">
        <div class="row"><b>Order #${esc(String(o.id).slice(0, 6).toUpperCase())} · Table ${esc(o.table)}</b><span class="muted">${money(o.total)}</span></div>
        <div class="steps">${steps.map(([, label], i) => `<span class="${i <= idx ? 'on' : ''}">${label}</span>`).join('')}</div>
      </div>`;
  });
}

/* ---------- AI Dish Finder ---------- */
function openFinder() {
  const { root } = openSheet(`
    <h2>AI Dish Finder</h2>
    <p class="desc">Point the camera at a dish. The AI recognises it and opens its 3D card.</p>
    <div id="finder"></div>
    <div class="stack"><button id="finder-close" class="btn ghost">Close</button></div>`, () => stopCamera?.());
  $('#finder-close', root).addEventListener('click', () => { stopCamera?.(); $('#overlay').innerHTML = ''; });
  startFinder($('#finder', root), dishes, (dish) => { stopCamera?.(); openDish(dish); })
    .then((stop) => { stopCamera = stop; })
    .catch((err) => { console.error(err); $('#finder', root).innerHTML = '<p class="note">Camera or AI model unavailable. Allow camera access and use https.</p>'; });
}
