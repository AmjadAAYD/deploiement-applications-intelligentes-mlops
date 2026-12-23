// Adresse et cle de l'API : lues dans app_mobile/.env (voir .env.example).
//   navigateur du poste (npm run web) : http://localhost:8000
//   emulateur Android                 : http://10.0.2.2:8000
//   telephone / APK sur le meme wifi  : EXPO_PUBLIC_API_URL dans .env
const surPoste = typeof document !== 'undefined' || Boolean(globalThis.process?.versions?.node);
export const API = {
  url: process.env.EXPO_PUBLIC_API_URL || (surPoste ? 'http://localhost:8000' : 'http://10.0.2.2:8000'),
  cle: process.env.EXPO_PUBLIC_API_KEY ?? '',
};
