// DishDrop AR — app settings

export const APP = {
  name: 'Omeza',
  tagline: 'Coffee · Pastries · Tangier',
  currency: 'MAD',
  tables: 8,
  // Shown in the footer of every screen. Keep it unless the café officially adopts the app.
  notice: 'DishDrop AR · student concept demo, not the official Omeza app',
};

// Paste the web config from Firebase console > Project settings > Your apps > Web app.
// Leave it as null to run in LOCAL DEMO MODE (data saved in this browser only;
// menu, kitchen and admin stay in sync between tabs of the same browser).
export const FIREBASE_CONFIG = null;
/* Example:
export const FIREBASE_CONFIG = {
  apiKey: '...',
  authDomain: 'your-project.firebaseapp.com',
  projectId: 'your-project',
  appId: '...',
};
*/

// Folder containing the Teachable Machine export (model.json, metadata.json, weights.bin)
export const AI_MODEL_URL = 'ai-model/';
// Minimum confidence before the AI Dish Finder suggests a dish
export const AI_THRESHOLD = 0.85;
