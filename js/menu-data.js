// Default menu for Coffee X, a fictional demo café.
// glb / usdz = 3D model files in models/.
//   Scanned by us with KIRI Engine: cappuccino, lemon-cheesecake.
//   From Sketchfab (CC licence, credited in README): croissant, donut, cinnamon-roll, muffin, hot-chocolate, iced-latte.
//   A dish whose model file is not uploaded yet simply shows no 3D/AR.
// aiLabel = class name used in the Teachable Machine model.

export const CATEGORIES = [
  'Pastries',
  'Cakes',
  'Hot Coffee',
  'Chocolate & Tea',
  'Cold Drinks',
];

const d = (id, name, category, price, description, extra = {}) => ({
  id, name, category, price, description, available: true,
  glb: '', usdz: '', aiLabel: '', verify: false, ...extra,
});

const model = (file, aiLabel) => ({
  glb: `models/${file}.glb`, usdz: `models/${file}.usdz`, aiLabel,
});

export const SEED_DISHES = [
  // Pastries
  d('croissant', 'Butter Croissant', 'Pastries', 12, 'Flaky, golden croissant made with real butter.', model('croissant', 'croissant')),
  d('cinnamon-roll', 'Cinnamon Roll', 'Pastries', 20, 'Soft swirled roll with cinnamon sugar and a vanilla glaze.', { ...model('cinnamon-roll', 'cinnamon_roll'), chef: true }),
  d('donut', 'Donut Platter (12)', 'Pastries', 120, 'Twelve assorted glazed donuts to share: chocolate, caramel, pink and sprinkles.', model('donut', 'donut')),
  d('muffin', 'Blueberry Muffin', 'Pastries', 18, 'Golden muffin with juicy blueberries, baked in a paper case.', model('muffin', 'muffin')),
  d('pain-chocolat', 'Pain au Chocolat', 'Pastries', 14, 'Croissant dough rolled around two bars of dark chocolate.'),

  // Cakes
  d('lemon-cheesecake', 'Lemon Cheesecake', 'Cakes', 32, 'Creamy cheesecake on a biscuit base, with a lemon glaze and a fresh lemon slice.', { ...model('lemon-cheesecake', 'lemon_cheesecake'), chef: true }),
  d('chocolate-cake', 'Chocolate Fondant', 'Cakes', 30, 'Warm chocolate cake with a melting heart.'),
  d('carrot-cake', 'Carrot Cake', 'Cakes', 28, 'Spiced carrot cake with cream cheese frosting.'),
  d('tiramisu', 'Tiramisu', 'Cakes', 30, 'Mascarpone cream, coffee-soaked biscuits and cocoa.'),

  // Hot Coffee
  d('espresso', 'Espresso', 'Hot Coffee', 15, 'A short, intense shot of our house blend.'),
  d('americano', 'Americano', 'Hot Coffee', 18, 'Espresso lengthened with hot water.'),
  d('cappuccino', 'Cappuccino', 'Hot Coffee', 22, 'Espresso, steamed milk and a thick foam, with latte art.', { ...model('cappuccino', 'cappuccino'), chef: true }),
  d('latte', 'Caffè Latte', 'Hot Coffee', 22, 'Espresso with plenty of steamed milk.'),
  d('flat-white', 'Flat White', 'Hot Coffee', 24, 'Double ristretto with silky micro-foam.'),
  d('caramel-macchiato', 'Caramel Macchiato', 'Hot Coffee', 28, 'Vanilla milk, espresso and caramel drizzle.'),

  // Chocolate & Tea
  d('hot-chocolate', 'Hot Chocolate', 'Chocolate & Tea', 25, 'Rich hot chocolate made with melted dark chocolate.', model('hot-chocolate', 'hot_chocolate')),
  d('mint-tea', 'Moroccan Mint Tea', 'Chocolate & Tea', 12, 'Green tea with fresh mint, served in a teapot.'),
  d('chai-latte', 'Chai Latte', 'Chocolate & Tea', 24, 'Spiced black tea with steamed milk.'),

  // Cold Drinks
  d('iced-latte', 'Iced Latte', 'Cold Drinks', 25, 'Espresso, cold milk and ice.', model('iced-latte', 'iced_latte')),
  d('frappuccino', 'Caramel Frappé', 'Cold Drinks', 32, 'Blended iced coffee with caramel and whipped cream.'),
  d('orange-juice', 'Fresh Orange Juice', 'Cold Drinks', 15, 'Freshly squeezed oranges.'),
  d('lemonade', 'Mint Lemonade', 'Cold Drinks', 18, 'Lemon, fresh mint and ice.'),
];
