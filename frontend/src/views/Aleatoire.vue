<!-- src/views/Shuffle.vue -->
<template>

  <div class="p-8 md:m-5 mb-12">
    <!-- Titre principal de la page -->
    <div class="page-heading">
      <PlayIcon class="page-heading__icon page-heading__icon--gradient" />
      <h2 class="page-title page-title--section">Lecture aléatoire</h2>
    </div>

    
    <div class="flex flex-col gap-4 md:pr-10 md:pl-10">
      <div class="flex flex-col gap-4">
        <button 
        class="w-full bg-[#242424] border border-stroke-3 border-color-[url(#spotifint-gradient)] border-gray-700 rounded-xl px-6 py-4 text-xs font-black text-white hover:bg-[#333] transition-all whitespace-nowrap flex items-center justify-center gap-2 mb-6"
        @click="fetchRandomTracks"
        
      >
          <Shuffle class="w-6 h-6 stroke-[url(#spotifint-gradient)]"/> 
          {{ isShuffling ? 'Mélange...' : 'Mélanger les sons' }} 
        </button>
        <TransitionGroup 
          name="list" 
          tag="div" 
          class="flex flex-col gap-3"
        >
    <!-- Liste des sons (exactement comme sur la page d'accueil) -->
          <MusiqueBar 
            v-for="track in randomTracks" 
            :key="track.id" 
            :track="track" 
          />
        </TransitionGroup>
      </div>
    </div>

  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import SearchBar from '../components/SearchBar.vue'
import { Play as PlayIcon, Heart, Shuffle } from 'lucide-vue-next'
import MusiqueBar from '../components/MusiqueBar.vue'
import type { Musique } from '../types'
import {apihost} from '@/utils/api'
import { musicState } from '@/stores/musics'

const musicStore = musicState()

// 1. On crée une variable réactive pour stocker les titres de l'API
const recentTracks = ref<Musique>([])
const randomTracks = ref<Musique>([])
const loading = ref(true)
const isShuffling = ref(false)

// 2. Fonction pour appeler ton API
async function fetchRecentTracks() {
  isShuffling.value = true
  try {
    const response = await fetch(`${apihost}/sons/recent?limit=7`)
    if (!response.ok) throw new Error('Erreur réseau')
    
    const data = await response.json()
    setTimeout(() => {
      recentTracks.value = data // On remplit notre variable
      musicStore.setQueue(data)
      isShuffling.value = false
      loading.value = false
    }, 400)

    console.log("Titres récents chargés :", recentTracks.value)
  } catch (error) {
    console.error("Impossible de charger les musiques :", error)
    isShuffling.value = false
  }
}

async function fetchRandomTracks() {
  try {
    const response = await fetch(`${apihost}/sons/aleatoire`)
    if (!response.ok) throw new Error('Erreur réseau')
    
    const data = await response.json()
    randomTracks.value = data // On remplit notre variable
    musicStore.setQueue(data)
    console.log("Titres aléatoires chargés :", randomTracks.value)
  } catch (error) {
    console.error("Impossible de charger les musiques :", error)
  }
}

onMounted(() => {
  fetchRecentTracks()
  fetchRandomTracks()
})
</script>

<style scoped>
/* Pour s'assurer que le texte ne dépasse pas quand le titre est long */
.truncate {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.animate-spin-once {
  animation: spin 0.6s ease-in-out;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* 2. Animation de la liste (Vue TransitionGroup) */
/* Quand les éléments changent de place */
.list-move {
  transition: all 0.5s ease;
}

/* Quand les éléments entrent ou sortent */
.list-enter-active,
.list-leave-active {
  transition: all 0.4s ease;
}

.list-enter-from {
  opacity: 0;
  transform: translateY(20px);
}

.list-leave-to {
  opacity: 0;
  transform: translateX(-30px);
}

/* Pour que les éléments qui restent ne "sautent" pas pendant que d'autres sortent */
.list-leave-active {
  position: absolute;
  width: 100%;
}
</style>