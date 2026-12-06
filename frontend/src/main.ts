import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import './assets/main.css' // Ton fichier contenant @tailwind base; etc.
import router from './router'
import { initKeycloak } from './auth/keycloak'
import { useAuthStore } from './stores/user'

async function bootstrap() {
  const app = createApp(App)
  app.use(createPinia())

  // On récupère la session MiNET (si elle existe) avant d'activer le router,
  // pour que les gardes de routes connaissent déjà l'utilisateur.
  try {
    await initKeycloak()
    await useAuthStore().fetchProfile()
  } catch (error) {
    // Quoi qu'il arrive côté connexion, on affiche l'application
    console.error("Erreur pendant l'initialisation de la connexion :", error)
  }

  app.use(router)
  app.mount('#app')
}

bootstrap()
