<template>
  <div class="p-8 md:p-12 pb-32 md:pb-12">
    <HomeHeader class="md:hidden" />

    <div class="flex flex-col lg:grid lg:grid-cols-[2fr_1fr] gap-10 lg:gap-16">
      
      <!-- COLONNE GAUCHE (Derniers ajouts) -->
      <div class="order-2 lg:order-1">
        <div class="flex items-center gap-3 mb-6">
          <PlayIcon class="w-7 h-7 stroke-[url(#spotifint-gradient)]" />
          <h2 class="text-2xl font-bold">Dernier ajout :</h2>
        </div>

        <!-- On utilise 'recentTracks' au lieu de 'store.mockTracks' -->
        <div class="flex flex-col gap-4">
          <Musique 
            v-for="track in recentTracks" 
            :key="track.id" 
            :track="track" 
          />
          <!-- Petit message si rien n'est chargé -->
          <p v-if="recentTracks.length === 0" class="text-gray-500">Chargement des titres...</p>
        </div>
      </div>

      <!-- COLONNE DROITE (En Vedette) -->
      <!-- ... (garder ton code existant pour les vedettes) ... -->
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useMusicStore } from '../stores/musicStore'
import { Star as StarIcon, Play as PlayIcon } from 'lucide-vue-next'
import HomeHeader from '../components/HomeHeader.vue'
import Musique from '../components/Musique.vue'

const store = useMusicStore()

// 1. On crée une variable réactive pour stocker les titres de l'API
const recentTracks = ref([])

// 2. Fonction pour appeler ton API
async function fetchRecentTracks() {
  try {
    // Note : On utilise l'URL de ton API (ajuste le port si besoin)
    // On ajoute ?limit=7 si tu en veux précisément 7
    const response = await fetch('http://localhost:8000/sons/recent?limit=7')
    if (!response.ok) throw new Error('Erreur réseau')
    
    const data = await response.json()
    recentTracks.value = data // On remplit notre variable
    console.log("Titres récents chargés :", recentTracks.value)
  } catch (error) {
    console.error("Impossible de charger les musiques :", error)
  }
}

const vedettes = ref([])
async function fetchVedettes() {
  try {
    const response = await fetch('http://localhost:8000/sons/vedettes')
    console.log("Statut réponse :", response.status);
    if (!response.ok) throw new Error('Erreur réseau')
    
    const data = await response.json()
    console.log("Données reçues :", data);
    vedettes.value = data

    console.log("Titres en vedette chargés :", vedettes.value)
  } catch (error) {
    console.error("Impossible de charger les vedettes :", error)
  }
}

onMounted(async () => {
  await fetchRecentTracks()
  await fetchVedettes()
})
</script>