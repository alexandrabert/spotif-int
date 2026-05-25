<!-- src/views/Shuffle.vue -->
<template>

  <div class="p-8 md:m-5">
    <!-- Titre principal de la page -->
    <div 
      class="flex items-center gap-3 mb-6">
      <PlayIcon class="w-7 h-7 stroke-[url(#spotifint-gradient)]" />
      <h2 class="text-2xl font-bold">Lecture aléatoire</h2>
    </div>

    <SearchBar placeholder="Chercher dans les titres..." class="mb-5" />
    <div class="flex flex-col gap-4 md:pr-10 md:pl-10">
      <div class="flex flex-col gap-4">
        <button 
        class="w-full bg-[#242424] border border-stroke-3 border-color-[url(#spotifint-gradient)] border-gray-700 rounded-xl px-6 py-4 text-xs font-black text-white hover:bg-[#333] transition-all whitespace-nowrap flex items-center justify-center gap-2 mb-6"
        @click="fetchRandomTracks"
      >
      <Shuffle class="w-6 h-6 stroke-[url(#spotifint-gradient)]"/> 
      Mélanger les titres 
    </button>
    <!-- Liste des sons (exactement comme sur la page d'accueil) -->
          <MusiqueBar 
            v-for="track in randomTracks" 
            :key="track.id" 
            :track="track" 
          />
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



// 1. On crée une variable réactive pour stocker les titres de l'API
const recentTracks = ref([])
const randomTracks = ref([])

// 2. Fonction pour appeler ton API
async function fetchRecentTracks() {
  try {
    const response = await fetch('http://localhost:8000/sons/recent?limit=7')
    if (!response.ok) throw new Error('Erreur réseau')
    
    const data = await response.json()
    recentTracks.value = data // On remplit notre variable
    console.log("Titres récents chargés :", recentTracks.value)
  } catch (error) {
    console.error("Impossible de charger les musiques :", error)
  }
}

async function fetchRandomTracks() {
  try {
    const response = await fetch('http://localhost:8000/sons/aleatoire')
    if (!response.ok) throw new Error('Erreur réseau')
    
    const data = await response.json()
    randomTracks.value = data // On remplit notre variable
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
</style>