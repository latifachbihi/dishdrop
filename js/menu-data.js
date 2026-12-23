// Default menu for Coffee X, a fictional demo café.
// glb / usdz = 3D model files in models/.
//   Scanned by us with KIRI Engine: cappuccino, lemon-cheesecake, tiramisu, lemon-tart.
//   Made by us in code (tools/): cinnamon-roll and the drinks (espresso, americano, flat-white, latte, hot-chocolate, mint-tea, iced-latte, orange-juice, lemonade).
//   From Sketchfab (credited in README): muffin, donut.
//   Every dish on this menu has a 3D model.
// aiLabel = class name used in the Teachable Machine model.

export const CATEGORIES = [
  'Hot Coffee',
  'Cakes',
  'Pastries',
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
  d('cinnamon-roll', 'Cinnamon Roll', 'Pastries', 20, 'Soft swirled roll with cinnamon sugar and a vanilla glaze.', { ...model('cinnamon-roll', 'cinnamon_roll'), chef: true }),
  d('donut', 'Donut Platter (12)', 'Pastries', 120, 'Twelve assorted glazed donuts to share: chocolate, caramel, pink and sprinkles.', model('donut', 'donut')),
  d('muffin', 'Blueberry Muffin', 'Pastries', 18, 'Golden muffin with juicy blueberries, baked in a paper case.', model('muffin', 'muffin')),

  // Cakes
  d('tiramisu', 'Tiramisu', 'Cakes', 30, 'Layers of coffee-soaked sponge and mascarpone cream, topped with chocolate shavings.', { ...model('tiramisu', 'tiramisu'), chef: true }),
  d('lemon-tart', 'Lemon Tart', 'Cakes', 28, 'Shortcrust tart with a smooth lemon dome, a cream ruffle and a sugar daisy.', { ...model('lemon-tart', 'lemon_tart'), chef: true }),
  d('lemon-cheesecake', 'Lemon Cheesecake', 'Cakes', 32, 'Creamy cheesecake on a biscuit base, with a lemon glaze and a fresh lemon slice.', { ...model('lemon-cheesecake', 'lemon_cheesecake'), chef: true }),

  // Hot Coffee
  d('espresso', 'Espresso', 'Hot Coffee', 15, 'A short, intense shot of our house blend.', model('espresso', 'espresso')),
  d('americano', 'Americano', 'Hot Coffee', 18, 'Espresso lengthened with hot water.', model('americano', 'americano')),
  d('cappuccino', 'Cappuccino', 'Hot Coffee', 22, 'Espresso, steamed milk and a thick foam, with latte art.', { ...model('cappuccino', 'cappuccino'), chef: true }),
  d('flat-white', 'Flat White', 'Hot Coffee', 24, 'Double ristretto with silky micro-foam.', model('flat-white', 'flat_white')),
  d('latte', 'Caffè Latte', 'Hot Coffee', 22, 'Espresso with plenty of steamed milk and a light foam.', model('latte', 'latte')),

  // Chocolate & Tea
  d('hot-chocolate', 'Hot Chocolate', 'Chocolate & Tea', 25, 'Rich hot chocolate with mini marshmallows.', model('hot-chocolate', 'hot_chocolate')),
  d('mint-tea', 'Moroccan Mint Tea', 'Chocolate & Tea', 12, 'Green tea with fresh mint, served in a traditional glass.', model('mint-tea', 'mint_tea')),

  // Cold Drinks
  d('iced-latte', 'Iced Latte', 'Cold Drinks', 25, 'Espresso over cold milk and ice.', model('iced-latte', 'iced_latte')),
  d('orange-juice', 'Fresh Orange Juice', 'Cold Drinks', 15, 'Freshly squeezed oranges.', model('orange-juice', 'orange_juice')),
  d('lemonade', 'Mint Lemonade', 'Cold Drinks', 18, 'Lemon, fresh mint and ice.', model('lemonade', 'lemonade')),
];
