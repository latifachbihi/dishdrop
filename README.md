# DishDrop AR — Interactive 3D Restaurant Menu

Scan the QR code on your table, see each dish in 3D **on the real table at real size**, order from inside AR, and watch the order reach the kitchen live.

Demo restaurant: **Coffee X**, a fictional café used to show the concept. This is a student concept demo.

| Page | Who | What it does |
|---|---|---|
| `index.html?table=3` | Customer (iPhone) | Menu by category, 3D dish cards, AR on the table, cart, order, live order status, AI Dish Finder |
| `kitchen.html` | Kitchen (PC) | Live orders in 3 columns: New, Preparing, Served; sound on new order |
| `admin.html` | Manager (PC) | Edit prices, mark sold out, add dishes, today's orders and revenue |
| `qr.html` | Manager | Printable QR card for each table |

## Stack

| Role | Technology |
|---|---|
| App and UI | HTML, CSS, JavaScript (no build step) |
| 3D viewer and AR | Google `<model-viewer>`: AR Quick Look (ARKit) on iPhone, Scene Viewer (ARCore) on Android |
| Order button inside AR | AR Quick Look custom action banner (`callToAction`) |
| Database | Firebase Firestore (live menu and orders) |
| 3D capture | KIRI Engine on iPhone (photogrammetry), cleaned and converted with Python (trimesh + USD) |
| AI | Teachable Machine image model in TensorFlow.js |
| Hosting | GitHub Pages (https, needed for camera and AR) |

## 1. Run it now (local demo mode)

With `FIREBASE_CONFIG = null` in `js/config.js`, everything works in **local demo mode**: data is stored in the browser, and the menu, kitchen and admin pages stay in sync between tabs of the same browser. Good for testing on one PC.

1. Upload the folder to GitHub and turn on GitHub Pages (Settings → Pages → branch `main`, folder `/`).
2. Open `https://<user>.github.io/<repo>/` on the iPhone.

## 2. Turn on Firebase (to sync phone ↔ kitchen PC)

1. https://console.firebase.google.com → **Add project** (Google Analytics not needed).
2. **Build → Firestore Database → Create database** → start in **test mode** → location close to Morocco (e.g. `europe-west1`).
3. **Project settings (gear) → Your apps → Web `</>`** → register the app → copy the `firebaseConfig` object.
4. Paste it into `js/config.js` as `FIREBASE_CONFIG`.
5. Open `admin.html` once: the default menu is written to Firestore automatically.

Demo security rules (Firestore → Rules). They are open on purpose for the demo; in a real deployment, write access to `dishes` would require staff login:

```
rules_version = '2';
service cloud.firestore {
  match /databases/{db}/documents {
    match /dishes/{id} { allow read, write: if true; }
    match /orders/{id} { allow read, create, update: if true; }
  }
}
```

Firebase Storage is not used: it now requires the paid Blaze plan, so the 3D files are hosted on GitHub Pages instead.

## 3. 3D models

| Dish | File | Source |
|---|---|---|
| Cappuccino | `models/cappuccino.glb/.usdz` | Scanned by us (KIRI Engine, Photo Scan) |
| Lemon Cheesecake | `models/lemon-cheesecake.glb/.usdz` | Scanned by us (KIRI Engine, Photo Scan) |
| Tiramisu | `models/tiramisu.glb/.usdz` | Scanned by us (KIRI Engine, Photo Scan) |
| Lemon Tart | `models/lemon-tart.glb/.usdz` | Scanned by us (KIRI Engine, Photo Scan) |
| 9 drinks (espresso, americano, flat white, latte, hot chocolate, mint tea, iced latte, orange juice, lemonade) | `models/<name>.glb/.usdz` | Made by us in code (`tools/make_drinks.py`) |
| Cinnamon Roll | `models/cinnamon-roll.glb/.usdz` | Procedural model made by us (`tools/cinnamon_roll.py`), or Sketchfab |
| Blueberry Muffin | `models/muffin.glb/.usdz` | Sketchfab, CC BY (see Credits), reduced from 2.5M to 100k triangles |
| Donut Platter | `models/donut.glb/.usdz` | Sketchfab (see Credits) |

How we scan a dish: KIRI Engine → **Photo Scan** → 40–70 photos in 3 circles around the plate → export OBJ → crop the table, level, scale to real size, export GLB + USDZ.

A dish whose model file is missing just shows no 3D/AR in the menu, so models can be added one by one.

### Credits (Sketchfab models)

- "Assorted Glazed Donuts for Sweet Cravings" by [author], [licence]: [Sketchfab link]
- "Muffin HD" by artscan3d, CC BY 4.0: https://sketchfab.com/3d-models/muffin-hd-e0f45130a62f475c86ccdad952160580

## 4. Train the AI Dish Finder

1. https://teachablemachine.withgoogle.com → **Image project → Standard image model**.
2. One class per dish, named exactly like the `aiLabel` field: `cappuccino`, `lemon_cheesecake`, `croissant`, `cinnamon_roll`, `donut`, `muffin`, plus a class `none` (empty table, hands, background).
3. 50 to 100 photos per class from the webcam or uploads, from different angles and lights → **Train model**.
4. **Export model → TensorFlow.js → Download** → unzip `model.json`, `metadata.json`, `weights.bin` into `ai-model/`.

## Menu data

`js/menu-data.js` holds the default Coffee X menu (16 dishes, all in 3D). After changing it, open `admin.html` and click **Reset menu to default** to load it into Firestore.

## Folder

```
index.html      customer menu
kitchen.html    kitchen display
admin.html      manager dashboard
qr.html         table QR cards
css/style.css   Coffee X theme
js/config.js    restaurant name, tables, Firebase config, AI settings
js/menu-data.js default menu
js/store.js     Firestore or local demo data layer
js/menu.js      customer logic (3D, AR, cart, order tracking)
js/ai.js        AI Dish Finder
models/         3D models (.glb + .usdz)
ai-model/       Teachable Machine export goes here
images/         UI images
```
