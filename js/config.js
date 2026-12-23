// DishDrop AR — app settings

export const APP = {
  name: 'Coffee X',
  tagline: 'Coffee · Pastries · Cakes',
  currency: 'MAD',
  tables: 8,
  // Shown in the footer of every screen.
  notice: 'DishDrop AR · student concept demo · Coffee X is a fictional café',
};

// Paste the web config from Firebase console > Project settings > Your apps > Web app.
// Leave it as null to run in LOCAL DEMO MODE (data saved in this browser only;
// menu, kitchen and admin stay in sync between tabs of the same browser).
export const FIREBASE_CONFIG = {
  apiKey: 'AIzaSyD368prV5qVPizY6U14fAL2NndkeFy9duY',
  authDomain: 'dishdrop-95cd1.firebaseapp.com',
  projectId: 'dishdrop-95cd1',
  storageBucket: 'dishdrop-95cd1.firebasestorage.app',
  messagingSenderId: '855632691299',
  appId: '1:855632691299:web:d516ee20bd7ab06ca63856',
};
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
