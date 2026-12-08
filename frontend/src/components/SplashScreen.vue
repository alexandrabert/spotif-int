<!-- Écran d'accueil : le logo pendant 3 s à chaque ouverture de l'app (clic pour passer) -->
<template>
  <Transition name="splash">
    <div
      v-if="visible"
      class="fixed inset-0 z-[300] bg-[#121212] flex items-center justify-center cursor-pointer"
      @click="hide"
    >
      <img src="/logo/SpotifINTlogoTextBlanc.svg" alt="Spotif'INT" class="splash-logo w-56 md:w-72 h-auto" />
    </div>
  </Transition>
</template>

<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { LOGIN_RETURN_KEY } from '@/auth/session'

const SPLASH_MS = 3000
// Pas au retour de la connexion MiNET (réussie ou non) : l'app est déjà ouverte
const backFromLogin = sessionStorage.getItem(LOGIN_RETURN_KEY) === '1'
sessionStorage.removeItem(LOGIN_RETURN_KEY)
const visible = ref(!backFromLogin && !new URLSearchParams(window.location.search).has('erreur'))
let timer: number | undefined

function hide() {
  visible.value = false
  window.clearTimeout(timer)
}

onMounted(() => {
  if (visible.value) timer = window.setTimeout(hide, SPLASH_MS)
})
onBeforeUnmount(() => window.clearTimeout(timer))
</script>

<style scoped>
.splash-logo {
  animation: splash-in 0.9s cubic-bezier(0.22, 1, 0.36, 1) both;
}
@keyframes splash-in {
  from { opacity: 0; transform: scale(0.9); }
  to { opacity: 1; transform: scale(1); }
}
.splash-leave-active {
  transition: opacity 0.5s ease;
}
.splash-leave-to {
  opacity: 0;
}
@media (prefers-reduced-motion: reduce) {
  .splash-logo { animation: none; }
}
</style>
