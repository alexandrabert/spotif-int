<!-- Login.vue : logo seul 2 s à l'ouverture, puis il remonte et les boutons apparaissent -->
<template>
  <div class="fixed inset-0 z-[70] bg-fond flex items-center justify-center p-8 overflow-y-auto">
    <div class="flex flex-col items-center w-full max-w-xs">
      <div class="login-logo" :style="logoStyle">
        <BrandLogo variant="full" class="w-56 md:w-72 h-auto" :class="{ 'splash-in': playIntro }" />
      </div>

      <div ref="actions" class="login-actions w-full flex flex-col gap-3 mt-12" :class="{ 'login-actions--hidden': !introDone }">
        <p v-if="loginError" class="txt-s text-rouge text-center" role="alert">{{ loginError }}</p>
        <button type="button" class="btn-primary w-full py-3 txt-m" @click="login">Se connecter</button>
        <router-link to="/accueil" class="btn-secondary w-full py-3 txt-m">Continuer sans compte</router-link>

        <!-- Accès admin temporaire : visible uniquement en dev (npm run dev + VITE_DEV_ADMIN_TOKEN) -->
        <div v-if="isDevAdminAvailable" class="mt-6 border border-dashed border-orange/60 rounded-[1.75rem] p-4 text-center">
          <p class="txt-xs text-orange mb-3">Accès temporaire, en attendant la configuration du Keycloak MiNET.</p>
          <button type="button" class="btn w-full bg-orange text-white" @click="loginAsDevAdmin">Connexion admin temporaire</button>
          <p v-if="devError" class="txt-xs text-rouge mt-2">{{ devError }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/user'
import { isDevAdminAvailable } from '@/auth/session'
import BrandLogo from '@/components/ui/BrandLogo.vue'
import { INTRO_MS, takeLoginIntro } from '@/utils/intro'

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

// --- Ouverture : le logo seul au centre, puis il remonte pour laisser la place aux boutons ---
const playIntro = takeLoginIntro() && !route.query.erreur
const introDone = ref(!playIntro)
const actions = ref<HTMLElement | null>(null)
const shift = ref(0) // décalage du logo vers le bas pour qu'il soit au centre de l'écran
let timer: number | undefined

const logoStyle = computed(() => ({
  transform: `translateY(${introDone.value ? 0 : shift.value}px)`,
}))

onMounted(() => {
  if (!playIntro) return
  // Hauteur des boutons (+ marge) : le logo descend de la moitié pour être centré
  const el = actions.value
  if (el) shift.value = (el.offsetHeight + parseFloat(getComputedStyle(el).marginTop)) / 2
  timer = window.setTimeout(() => (introDone.value = true), INTRO_MS)
})
onBeforeUnmount(() => window.clearTimeout(timer))
</script>

<style scoped>
.login-logo {
  transition: transform 0.7s cubic-bezier(0.22, 1, 0.36, 1);
}
.login-actions {
  transition: opacity 0.5s ease 0.25s, transform 0.6s cubic-bezier(0.22, 1, 0.36, 1) 0.15s;
}
.login-actions--hidden {
  opacity: 0;
  transform: translateY(16px);
  pointer-events: none;
}
.splash-in {
  animation: splash-in 0.9s cubic-bezier(0.22, 1, 0.36, 1) both;
}
@keyframes splash-in {
  from { opacity: 0; transform: scale(0.9); }
  to { opacity: 1; transform: scale(1); }
}
@media (prefers-reduced-motion: reduce) {
  .login-logo, .login-actions { transition: none; }
  .splash-in { animation: none; }
}
</style>
