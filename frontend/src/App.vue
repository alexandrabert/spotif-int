<template>
  <div class="h-screen w-full bg-[#121212] text-white flex font-sans overflow-hidden">
    
    <!-- 1. Gradient Global (Indispensable ici pour être partagé par tous les composants) -->
    <svg width="0" height="0" class="absolute w-0 h-0 pointer-events-none">
      <defs>
        <linearGradient id="spotifint-gradient" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="24" y2="0">
          <stop offset="0%" stop-color="#2566EB" />
          <stop offset="100%" stop-color="#22CBEE" />
        </linearGradient>
      </defs>
    </svg>

    <!-- 2. SIDEBAR (Desktop) -->
    <Sidebar class="hidden md:flex shrink-0 z-50" />

    <!-- 3. ZONE CENTRALE (Scrollable) -->
    <main class="flex-1 h-full overflow-y-auto lg:pb-1 pb-18  relative">
      <router-view />
    </main>

    <!-- 4. NAVIGATION BASSE (Mobile) -->
    <BottomNav />
    <!-- 5. MINI LECTEUR (Mobile, s'affiche si une musique est chargée et pas en plein écran) -->
    <transition name="slide-up-mini">
      <div v-if="musicStore.currentTrack && !musicStore.trackFullPlayerOn" 
      :track="musicStore.currentTrack"
        class="md:hidden fixed bottom-[70px] left-0 w-full px-3 z-40 pointer-events-none">
        <MiniPlayerMobile class="pointer-events-auto"/>
      </div>
    </transition>

    <!-- 6. LECTEUR PLEIN ÉCRAN (Mobile) -->
    <transition name="slide-up">
      <LecteurComplet 
        v-if="musicStore.trackFullPlayerOn && musicStore.currentTrack && isMobile" 
        :currentTrack="musicStore.currentTrack"
        class="md:hidden z-[100]"
      />
    </transition>

  </div>
</template>

<script setup lang="ts">
import { onMounted, onBeforeUnmount, ref } from 'vue'
import { musicState } from './stores/musics' 
import Sidebar from './components/SideBar.vue'
import BottomNav from './components/BottomBar.vue'
import LecteurComplet from './components/LecteurComplet.vue'
import MiniPlayerMobile from './components/MiniPlayerMobile.vue'
import { Play as PlayIcon, Pause as PauseIcon, SkipBack, SkipForward } from 'lucide-vue-next'
const musicStore = musicState()

const isMobile = ref(false)

function updateIsMobile() {
  isMobile.value = window.matchMedia('(max-width: 767px)').matches
  if (!isMobile.value) {
    musicStore.trackFullPlayerOn = false
  }
}

onMounted(() => {
  updateIsMobile()
  window.addEventListener('resize', updateIsMobile)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', updateIsMobile)
})
</script>

<style>
/* --- TRANSITION LECTEUR PLEIN ÉCRAN --- */
.slide-up-enter-active, 
.slide-up-leave-active {
  transition: transform 1s cubic-bezier(0.32, 0.72, 0, 1), opacity 0.25s ease;
  will-change: transform, opacity;
}

.slide-up-enter-from, 
.slide-up-leave-to {
  transform: translateY(12%);
  opacity: 0;
}

.slide-up-enter-to,
.slide-up-leave-from {
  transform: translateY(0);
  opacity: 1;
}

.slide-up-mini-enter-active, 
.slide-up-mini-leave-active {
  transition: transform 0.35s cubic-bezier(0.32, 0.72, 0, 1), opacity 0.25s ease;
}

/* État de départ : légère position basse pour un effet de montée discrète */
.slide-up-mini-enter-from, 
.slide-up-mini-leave-to {
  transform: translateY(12%); 
  opacity: 0;
}

/* État final : il reprend sa place (bottom-70px) */
.slide-up-mini-enter-to, 
.slide-up-mini-leave-from {
  transform: translateY(0);
  opacity: 1;
}

/* Optionnel : évite les clignotements sur mobile */
.md\:hidden {
  -webkit-backface-visibility: hidden;
  backface-visibility: hidden;
}
</style>