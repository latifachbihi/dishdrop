// Default menu, transcribed from Omeza's menu boards (Tangier).
// verify: true = price or name was hard to read on the photos — check it at the café.
// glb / usdz = 3D model files (placeholders for now, replace with your Scaniverse scans).
// aiLabel = class name used in the Teachable Machine model.

export const CATEGORIES = [
  'Pastries',
  'Hot Gallery',
  'Choco Gallery',
  'Black Gallery',
  'Speciality Coffee',
  'Cold Gallery',
  'Frappuccino',
  'Toppings',
];

const d = (id, name, category, price, description, extra = {}) => ({
  id, name, category, price, description, available: true,
  glb: '', usdz: '', aiLabel: '', verify: false, ...extra,
});

const model = (file, aiLabel) => ({
  glb: `models/${file}.glb`, usdz: `models/${file}.usdz`, aiLabel,
});

export const SEED_DISHES = [
  // Pastries (the AR stars)
  d('cinnamon-large', 'Cinnamon Roll Large', 'Pastries', 20, 'Soft swirled roll with cinnamon sugar and a thick vanilla glaze.', { ...model('cinnamon-roll-large', 'cinnamon_roll'), chef: true }),
  d('cinnamon-small', 'Cinnamon Roll Small', 'Pastries', 15, 'The same swirl in a smaller size, topped with caramel cream.', model('cinnamon-roll-small', 'cinnamon_roll')),
  d('chimney-large', 'Chimney Cake Large', 'Pastries', 30, 'Hungarian spit cake rolled in sugar, crisp outside and fluffy inside. Add toppings.', { ...model('chimney-cake', 'chimney_cake'), verify: true }),
  d('chimney-cone', 'Chimney Cake Cone', 'Pastries', 15, 'Chimney cake shaped as a cone and filled with cream.', { ...model('chimney-cone', 'chimney_cone'), verify: true }),

  // Hot Gallery
  d('cafe-aromatise', 'Café Aromatisé', 'Hot Gallery', 15, 'Coffee with a flavoured syrup of your choice.', { verify: true }),
  d('cappuccino-omeza', 'Cappuccino Omeza', 'Hot Gallery', 23, 'The house cappuccino: espresso, steamed milk and a thick foam.', { ...model('cappuccino', 'cappuccino'), chef: true }),
  d('babyccino', 'Babyccino', 'Hot Gallery', 23, 'Frothy steamed milk for the little ones, no coffee.'),
  d('macchiato', 'Macchiato', 'Hot Gallery', 23, 'Espresso marked with a spoon of milk foam.'),
  d('latte-macchiato', 'Latte Macchiato', 'Hot Gallery', 17, 'Layered milk and espresso in a tall glass.', { verify: true }),
  d('cortado', 'Cortado', 'Hot Gallery', 23, 'Espresso cut with an equal amount of warm milk.'),
  d('con-panna', 'Con Panna', 'Hot Gallery', 23, 'Espresso topped with whipped cream.'),
  d('bonbon', 'BonBon', 'Hot Gallery', 25, 'Espresso over sweetened condensed milk.'),
  d('cappuccino-aromatise', 'Cappuccino Aromatisé', 'Hot Gallery', 28, 'Cappuccino with a flavoured syrup.'),
  d('cappuccino-chantilly', 'Cappuccino Chantilly', 'Hot Gallery', 28, 'Cappuccino crowned with Chantilly cream.'),
  d('mokaccino', 'Mokaccino', 'Hot Gallery', 28, 'Espresso, chocolate and steamed milk.'),
  d('diablo', 'Diablo', 'Hot Gallery', 28, 'A bold signature coffee drink.'),
  d('affogato', 'Affogato', 'Hot Gallery', 28, 'A scoop of ice cream drowned in hot espresso.'),

  // Choco Gallery
  d('chocolat-chaud', 'Chocolat Chaud', 'Choco Gallery', 32, 'Rich hot chocolate made with melted chocolate.', model('chocolat-chaud', 'chocolat_chaud')),
  d('chocolat-fondu-banane', 'Chocolat Fondu + Banane', 'Choco Gallery', 36, 'Melted chocolate with fresh banana.'),
  d('bianco-nero', 'Bianco Nero', 'Choco Gallery', 36, 'White and dark chocolate together.'),
  d('choco-caramello', 'Choco Caramello', 'Choco Gallery', 36, 'Hot chocolate with caramel.'),
  d('chocolat-latte', 'Chocolat Latte', 'Choco Gallery', 36, 'Chocolate and milk, light and creamy.'),
  d('choco-monte-cristo', 'Choco Monte Cristo', 'Choco Gallery', 38, 'The richest chocolate drink on the menu.'),

  // Black Gallery (pure origin coffees)
  d('espresso', 'Espresso', 'Black Gallery', 18, 'Single-origin espresso shot.'),
  d('ristretto', 'Ristretto', 'Black Gallery', 18, 'A shorter, more intense espresso.'),
  d('americano', 'Americano', 'Black Gallery', 18, 'Espresso lengthened with hot water.'),
  d('double-espresso', 'Double Espresso', 'Black Gallery', 25, 'Two shots of single-origin espresso.'),

  // Speciality coffee (36 MAD each)
  d('chemex', 'Chemex', 'Speciality Coffee', 36, 'Slow pour-over through a thick paper filter: clean and bright.'),
  d('v60', 'V60', 'Speciality Coffee', 36, 'Hand-poured filter coffee with a light body.'),
  d('kalita', 'Kalita', 'Speciality Coffee', 36, 'Flat-bottom pour-over for an even, balanced cup.'),
  d('french-press', 'French Press', 'Speciality Coffee', 36, 'Full-bodied immersion brew.'),
  d('syphon', 'Syphon', 'Speciality Coffee', 36, 'Vacuum-brewed coffee, a show at the table.'),
  d('aeropress', 'AeroPress', 'Speciality Coffee', 36, 'Pressure-brewed, smooth and rich.'),
  d('turkish', 'Turkish', 'Speciality Coffee', 36, 'Finely ground coffee simmered in a cezve.'),

  // Cold Gallery
  d('ice-espresso', 'Ice Espresso', 'Cold Gallery', 18, 'Espresso over ice.'),
  d('ice-latte', 'Ice Latte Coffee', 'Cold Gallery', 22, 'Espresso, cold milk and ice.'),
  d('spanish-ice', 'Spanish Ice Coffee', 'Cold Gallery', 28, 'Iced latte sweetened with condensed milk.'),
  d('ice-caramel-macchiato', 'Ice Caramel Macchiato', 'Cold Gallery', 28, 'Cold milk, espresso and caramel drizzle.'),
  d('vanilla-ice', 'Vanilla Ice Coffee', 'Cold Gallery', 28, 'Iced coffee with vanilla.', { verify: true }),
  d('coffee-cola', 'Coffee Cola', 'Cold Gallery', 28, 'Espresso and cola over ice.', { verify: true }),

  // Frappuccino (36 MAD)
  d('frap-oreo', 'Frappuccino Oreo', 'Frappuccino', 36, 'Blended iced coffee with Oreo.'),
  d('frap-kinder', 'Frappuccino Kinder', 'Frappuccino', 36, 'Blended iced coffee with Kinder.'),
  d('frap-lotus', 'Frappuccino Lotus', 'Frappuccino', 36, 'Blended iced coffee with Lotus biscuit.'),
  d('frap-cookies', 'Frappuccino Cookies', 'Frappuccino', 36, 'Blended iced coffee with cookies.'),
  d('frap-nutella', 'Frappuccino Nutella', 'Frappuccino', 36, 'Blended iced coffee with Nutella.'),
  d('frap-caramel', 'Frappuccino Caramel', 'Frappuccino', 36, 'Blended iced coffee with caramel.'),

  // Toppings (10 MAD) for chimney cakes
  ...[
    'Crème Chantilly', 'Crème Vanille', 'Crème Noisette', 'Crème Citron', 'Crème Cheese',
    'Chocolat', 'Nutella', 'Amlou', 'Caramel', 'Miel', 'Fraise', 'Pistache',
    'Kit Kat', 'Kinder', 'Oreo', 'Lotus', 'Banane', 'Coco', 'Amande', 'Noix Cajou', 'Noisette',
  ].map((n) => d(`top-${n.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/\s+/g, '-')}`,
    n, 'Toppings', 10, 'Topping for your chimney cake.')),
];
