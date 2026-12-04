// Data layer: Firebase Firestore when FIREBASE_CONFIG is set, otherwise a local demo store
// (localStorage + BroadcastChannel, synced between tabs of the same browser).
// Every page talks to the same small API:
//   subscribeDishes(cb) · saveDish(dish) · resetMenu()
//   addOrder(order) -> id · subscribeOrders(cb) · subscribeOrder(id, cb) · updateOrder(id, patch)
import { FIREBASE_CONFIG } from './config.js';
import { SEED_DISHES } from './menu-data.js';

let storePromise = null;

export function getStore() {
  if (!storePromise) storePromise = FIREBASE_CONFIG ? firebaseStore() : Promise.resolve(localStore());
  return storePromise;
}

export const toMillis = (t) => (t && t.toMillis ? t.toMillis() : t || Date.now());

/* ---------------- Firebase Firestore ---------------- */
async function firebaseStore() {
  const V = '10.12.2';
  const { initializeApp } = await import(`https://www.gstatic.com/firebasejs/${V}/firebase-app.js`);
  const fs = await import(`https://www.gstatic.com/firebasejs/${V}/firebase-firestore.js`);
  const app = initializeApp(FIREBASE_CONFIG);
  const db = fs.getFirestore(app);
  const dishesCol = fs.collection(db, 'dishes');
  const ordersCol = fs.collection(db, 'orders');

  async function seed(force = false) {
    const snap = await fs.getDocs(dishesCol);
    if (!snap.empty && !force) return;
    const batch = fs.writeBatch(db);
    if (force) snap.docs.forEach((x) => batch.delete(x.ref));
    SEED_DISHES.forEach((dish, i) => batch.set(fs.doc(dishesCol, dish.id), { ...dish, order: i }));
    await batch.commit();
  }
  await seed();

  return {
    mode: 'firebase',
    subscribeDishes: (cb) =>
      fs.onSnapshot(dishesCol, (s) =>
        cb(s.docs.map((x) => ({ id: x.id, ...x.data() })).sort((a, b) => (a.order ?? 999) - (b.order ?? 999)))),
    saveDish: (dish) => fs.setDoc(fs.doc(dishesCol, dish.id), dish, { merge: true }),
    resetMenu: () => seed(true),
    addOrder: async (order) =>
      (await fs.addDoc(ordersCol, { ...order, status: 'new', createdAt: fs.serverTimestamp() })).id,
    subscribeOrders: (cb) =>
      fs.onSnapshot(fs.query(ordersCol, fs.orderBy('createdAt', 'desc')), (s) =>
        cb(s.docs.map((x) => ({ id: x.id, ...x.data() })))),
    subscribeOrder: (id, cb) => fs.onSnapshot(fs.doc(ordersCol, id), (x) => cb({ id: x.id, ...x.data() })),
    updateOrder: (id, patch) => fs.updateDoc(fs.doc(ordersCol, id), patch),
  };
}

/* ---------------- Local demo store ---------------- */
function localStore() {
  const K = { dishes: 'dishdrop.dishes', orders: 'dishdrop.orders' };
  const channel = 'BroadcastChannel' in window ? new BroadcastChannel('dishdrop') : null;
  const listeners = { dishes: new Set(), orders: new Set() };

  const read = (k, fallback) => {
    try { return JSON.parse(localStorage.getItem(K[k])) ?? fallback; } catch { return fallback; }
  };
  const write = (k, v) => {
    try { localStorage.setItem(K[k], JSON.stringify(v)); } catch { /* storage full or blocked */ }
    emit(k);
    channel?.postMessage(k);
  };
  const emit = (k) => listeners[k].forEach((cb) => cb(k === 'dishes' ? dishes() : orders()));
  const dishes = () => read('dishes', null) ?? SEED_DISHES.map((x, i) => ({ ...x, order: i }));
  const orders = () => read('orders', []).sort((a, b) => b.createdAt - a.createdAt);

  channel && (channel.onmessage = (e) => emit(e.data));
  window.addEventListener('storage', (e) => {
    if (e.key === K.dishes) emit('dishes');
    if (e.key === K.orders) emit('orders');
  });

  const sub = (k, cb) => { listeners[k].add(cb); cb(k === 'dishes' ? dishes() : orders()); return () => listeners[k].delete(cb); };

  return {
    mode: 'local',
    subscribeDishes: (cb) => sub('dishes', cb),
    saveDish: async (dish) => {
      const list = dishes();
      const i = list.findIndex((x) => x.id === dish.id);
      if (i >= 0) list[i] = { ...list[i], ...dish }; else list.push({ ...dish, order: list.length });
      write('dishes', list);
    },
    resetMenu: async () => { localStorage.removeItem(K.dishes); write('dishes', dishes()); },
    addOrder: async (order) => {
      const id = Math.random().toString(36).slice(2, 8);
      write('orders', [...read('orders', []), { ...order, id, status: 'new', createdAt: Date.now() }]);
      return id;
    },
    subscribeOrders: (cb) => sub('orders', cb),
    subscribeOrder: (id, cb) => sub('orders', (list) => { const o = list.find((x) => x.id === id); if (o) cb(o); }),
    updateOrder: async (id, patch) =>
      write('orders', read('orders', []).map((o) => (o.id === id ? { ...o, ...patch } : o))),
  };
}
