<!-- LoginView.vue -->
<template>
  <div class="flex flex-col items-center justify-center h-screen gap-4">
    <h1 class="page-title page-title--section">Connexion avec MiNET</h1>
    <p v-if="loginError" class="text-sm text-red-400 max-w-sm text-center">{{ loginError }}</p>
    <button @click="login" class="bg-blue-500 text-white px-4 py-2 rounded">Se connecter</button>
    <router-link to="/accueil" class="text-blue-500 hover:underline text-sm">
      Continuer sans compte
    </router-link>

    <!-- Accès admin temporaire : visible uniquement en dev (npm run dev + VITE_DEV_ADMIN_TOKEN) -->
    <div v-if="isDevAdminAvailable" class="mt-8 border border-dashed border-amber-500/60 rounded-xl p-4 text-center max-w-sm">
      <p class="text-xs text-amber-400 mb-3">
        Accès temporaire, en attendant la configuration du Keycloak MiNET.
      </p>
      <button @click="loginAsDevAdmin" class="bg-amber-500 text-black font-bold px-4 py-2 rounded">
        Connexion admin temporaire
      </button>
      <p v-if="devError" class="text-xs text-red-400 mt-2">{{ devError }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/user'
import { isDevAdminAvailable } from '@/auth/session'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const devError = ref('')

// Erreurs renvoyées par le backend après un retour de Keycloak (/login?erreur=...)
const LOGIN_ERRORS: Record<string, string> = {
  config: "La connexion MiNET n'est pas encore configurée sur le serveur.",
  refus: 'Connexion annulée.',
  expiree: 'La connexion a expiré, réessaie.',
  echec: 'La connexion MiNET a échoué, réessaie dans un instant.',
}
const loginError = computed(() => {
  const code = route.query.erreur
  return typeof code === 'string' ? (LOGIN_ERRORS[code] ?? LOGIN_ERRORS.echec) : ''
})

function redirectTarget() {
  // Après connexion, on revient sur la page demandée (ou l'accueil)
  const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/accueil'
  // Uniquement un chemin interne (« //site.fr » enverrait vers un autre site)
  return redirect.startsWith('/') && !redirect.startsWith('//') ? redirect : '/accueil'
}

const login = () => {
  authStore.login(redirectTarget())
}

async function loginAsDevAdmin() {
  devError.value = ''
  if (await authStore.loginAsDevAdmin()) {
    router.push(redirectTarget())
  } else {
    devError.value = "Refusé par le backend : vérifie DEV_ADMIN_TOKEN dans backend/.env (même valeur) et relance npm run dev."
  }
}
</script>

