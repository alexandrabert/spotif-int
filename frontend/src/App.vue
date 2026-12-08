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
    <!-- Sur mobile, le passage mini ↔ plein écran est un « morphing » (View Transitions) :
         les transitions Vue sont alors coupées pour ne pas se superposer. -->
    <transition name="slide-up-mini" :css="!morphing">
      <div v-if="musicStore.currentTrack && !fullShown"
        class="md:hidden fixed bottom-[70px] left-0 w-full px-3 z-40 pointer-events-none">
        <MiniPlayerMobile class="pointer-events-auto"/>
      </div>
    </transition>

    <!-- 6. LECTEUR PLEIN ÉCRAN (Mobile) -->
    <transition name="slide-up" :css="!morphing">
      <LecteurComplet 
        v-if="fullShown && musicStore.currentTrack && isMobile" 
        :currentTrack="musicStore.currentTrack"
        class="md:hidden z-[100]"
      />
    </transition>

    <!-- 7. LOGO À L'OUVERTURE -->
    <SplashScreen />

  </div>
</template>

<script setup lang="ts">
import { nextTick, onMounted, onBeforeUnmount, ref, watch } from 'vue'
import { musicState } from './stores/musics' 
import Sidebar from './components/SideBar.vue'
import BottomNav from './components/BottomBar.vue'
import LecteurComplet from './components/LecteurComplet.vue'
import MiniPlayerMobile from './components/MiniPlayerMobile.vue'
import SplashScreen from './components/SplashScreen.vue'
const musicStore = musicState()

const isMobile = ref(false)

function updateIsMobile() {
  isMobile.value = window.matchMedia('(max-width: 767px)').matches
  if (!isMobile.value) {
    musicStore.trackFullPlayerOn = false
  }
}

// --- Morphing mini-lecteur ↔ plein écran (mobile) ---
// L'affichage suit `fullShown` (et non directement le store) : le navigateur doit photographier
// l'ancien écran AVANT que Vue ne le modifie. La pochette, le titre, l'auteur et les boutons
// portent le même `view-transition-name` dans les deux lecteurs : ils glissent de l'un à l'autre.
const fullShown = ref(musicStore.trackFullPlayerOn)
const morphing = ref(false)
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)')
let morphId = 0

function canMorph() {
  return isMobile.value && typeof document.startViewTransition === 'function'
    && !reducedMotion.matches && document.visibilityState === 'visible'
}

watch(() => musicStore.trackFullPlayerOn, (on) => {
  if (on === fullShown.value) return
  if (!canMorph()) {
    fullShown.value = on
    return
  }
  const id = ++morphId
  morphing.value = true
  const transition = document.startViewTransition(async () => {
    fullShown.value = on
    await nextTick()
  })
  transition.finished.finally(() => {
    if (id === morphId) morphing.value = false
  })
})

onMounted(() => {
  updateIsMobile()
  window.addEventListener('resize', updateIsMobile)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', updateIsMobile)
})
</script>

<style>
/* --- MORPHING MINI-LECTEUR ↔ PLEIN ÉCRAN (mobile, View Transitions) --- */
@media (max-width: 767px) {
  .vt-player { view-transition-name: vt-player; }
  .vt-cover { view-transition-name: vt-cover; }
  .vt-title { view-transition-name: vt-title; }
  .vt-artist { view-transition-name: vt-artist; }
  .vt-play { view-transition-name: vt-play; }
  .vt-next { view-transition-name: vt-next; }
}
::view-transition-group(vt-player),
::view-transition-group(vt-cover),
::view-transition-group(vt-title),
::view-transition-group(vt-artist),
::view-transition-group(vt-play),
::view-transition-group(vt-next) {
  animation-duration: 0.5s;
  animation-timing-function: cubic-bezier(0.22, 1, 0.36, 1);
}
/* Le cadre du lecteur s'agrandit (fond uni), son contenu apparaît en fin de course */
::view-transition-group(vt-player) {
  background: #1a1a1a;
  border-radius: 1.5rem;
  overflow: hidden;
}
::view-transition-old(vt-player),
::view-transition-new(vt-player) {
  height: 100%;
  object-fit: cover;
  object-position: top;
}
::view-transition-old(vt-player) {
  animation: vt-fade-out 0.15s ease both;
}
::view-transition-new(vt-player) {
  animation: vt-fade-in 0.25s 0.25s ease both;
}
/* Textes : agrandis sans être déformés, calés à gauche */
::view-transition-old(vt-title),
::view-transition-new(vt-title),
::view-transition-old(vt-artist),
::view-transition-new(vt-artist) {
  width: auto;
  height: 100%;
}
@keyframes vt-fade-in { from { opacity: 0; } to { opacity: 1; } }
@keyframes vt-fade-out { from { opacity: 1; } to { opacity: 0; } }

/* --- TRANSITION LECTEUR PLEIN ÉCRAN --- */
.slide-up-enter-active {
  transition: transform 0.45s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.3s ease;
  will-change: transform, opacity;
}
.slide-up-leave-active {
  transition: transform 0.3s cubic-bezier(0.4, 0, 1, 1), opacity 0.3s ease;
  will-change: transform, opacity;
}

.slide-up-enter-from, 
.slide-up-leave-to {
  transform: translateY(100%);
  opacity: 0.6;
}

.slide-up-enter-to,
.slide-up-leave-from {
  transform: translateY(0);
  opacity: 1;
}

.slide-up-mini-enter-active, 
.slide-up-mini-leave-active {
  transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.2s ease;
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

/* --- CHANGEMENT DE SON (lecteurs) --- */
/* Fondu enchaîné (halo, pochettes du mini-lecteur) */
.crossfade-enter-active,
.crossfade-leave-active {
  transition: opacity 0.45s ease;
}
.crossfade-leave-active {
  position: absolute;
}
.crossfade-enter-from,
.crossfade-leave-to {
  opacity: 0;
}

/* Pochette qui glisse : vers la gauche pour « suivant », vers la droite pour « précédent » */
.cover-next-enter-active,
.cover-next-leave-active,
.cover-prev-enter-active,
.cover-prev-leave-active {
  transition: transform 0.45s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.35s ease;
}
.cover-next-enter-from,
.cover-prev-leave-to {
  transform: translateX(18%) scale(0.92);
  opacity: 0;
}
.cover-next-leave-to,
.cover-prev-enter-from {
  transform: translateX(-18%) scale(0.92);
  opacity: 0;
}

/* Titre et nom : courte montée en fondu */
.text-fade-enter-active,
.text-fade-leave-active {
  transition: opacity 0.18s ease, transform 0.18s ease;
}
.text-fade-enter-from {
  opacity: 0;
  transform: translateY(6px);
}
.text-fade-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

/* Icône lecture / pause */
.icon-pop-enter-active,
.icon-pop-leave-active {
  transition: transform 0.12s ease, opacity 0.12s ease;
}
.icon-pop-enter-from,
.icon-pop-leave-to {
  transform: scale(0.6);
  opacity: 0;
}

@media (prefers-reduced-motion: reduce) {
  .slide-up-enter-active, .slide-up-leave-active,
  .slide-up-mini-enter-active, .slide-up-mini-leave-active,
  .cover-next-enter-active, .cover-next-leave-active,
  .cover-prev-enter-active, .cover-prev-leave-active,
  .text-fade-enter-active, .text-fade-leave-active,
  .icon-pop-enter-active, .icon-pop-leave-active {
    transition: opacity 0.15s ease;
    transform: none;
  }
}

/* --- PANNEAUX (menu playlist, signalement) --- */
.btn-gradient {
  display: inline-flex;
  align-items: center;
  gap: 0.375rem;
  border-radius: 0.75rem;
  padding: 0.75rem 1rem;
  font-size: 0.875rem;
  font-weight: 700;
  color: white;
  background-image: linear-gradient(to right, #2566eb, #22cbee);
  transition: filter 0.15s, opacity 0.15s;
}
.btn-gradient:hover:not(:disabled) {
  filter: brightness(1.1);
}
.btn-gradient:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

/* Fond assombri */
.sheet-fade-enter-active,
.sheet-fade-leave-active {
  transition: opacity 0.25s ease;
}
.sheet-fade-enter-from,
.sheet-fade-leave-to {
  opacity: 0;
}

/* Mobile : le panneau monte du bas */
.sheet-enter-active {
  transition: transform 0.4s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.25s ease;
}
.sheet-leave-active {
  transition: transform 0.25s cubic-bezier(0.4, 0, 1, 1), opacity 0.2s ease;
}
.sheet-enter-from,
.sheet-leave-to {
  transform: translateY(100%);
}

/* Ordinateur : fenêtre centrée qui apparaît en douceur */
@media (min-width: 768px) {
  .sheet {
    transform: translate(-50%, -50%);
  }
  .sheet-enter-from,
  .sheet-leave-to {
    opacity: 0;
    transform: translate(-50%, -46%) scale(0.97);
  }
}

@media (prefers-reduced-motion: reduce) {
  .sheet-enter-active,
  .sheet-leave-active,
  .sheet-fade-enter-active,
  .sheet-fade-leave-active {
    transition: opacity 0.15s ease;
  }
}

/* Optionnel : évite les clignotements sur mobile */
.md\:hidden {
  -webkit-backface-visibility: hidden;
  backface-visibility: hidden;
}
</style>