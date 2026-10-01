<template>
  <div class="p-8 md:p-12 pb-32 md:pb-12">
    <HomeHeader class="md:hidden" />
    <SearchBar 
      v-model="searchQuery"
      placeholder="Chercher dans les titres..." 
      class="mb-5"
    >
      <template #results>
        <SearchResults 
          :searchQuery="searchQuery"
          @select="onSearchSelect"
        />
      </template>
    </SearchBar>

    <!-- Afficher les résultats de recherche OU le contenu normal -->
    <div v-if="searchQuery.trim()">
      <!-- Les résultats sont affichés via le dropdown dans SearchResults -->
    </div>
    <div v-else class="flex flex-col lg:grid lg:grid-cols-[2fr_1fr] gap-10 lg:gap-16">
      
      <!-- COLONNE GAUCHE (Derniers ajouts) -->
      <div class="order-2 lg:order-1">
        <div class="page-heading">
          <PlayIcon class="page-heading__icon page-heading__icon--gradient" />
          <h2 class="page-title page-title--section">Dernier ajout :</h2>
        </div>

        <!-- On utilise 'recentTracks' au lieu de 'store.mockTracks' -->
        <div class="flex flex-col gap-4">
          <MusiqueBar 
            v-for="track in recentTracks" 
            :key="track.id" 
            :track="track"
          />
          <!-- Petit message si rien n'est chargé -->
          <p v-if="recentTracks.length === 0" class="text-gray-500">Chargement des titres...</p>
        </div>
      </div>

      <div class="order-1 lg:order-2 flex flex-col items-center lg:items-start">
        
        <div class="page-heading w-full lg:justify-start justify-left">
          <StarIcon class="page-heading__icon page-heading__icon--gradient" />
          <h2 class="page-title page-title--section">En vedette :</h2>
        </div>

        <!-- CONTENEUR VEDETTES 
             Mobile : Côte à côte (flex-row)
             Desktop : L'un sous l'autre (lg:flex-col)
        -->
        <div class="flex flex-row lg:flex-col gap-3 lg:gap-6 w-full justify-center lg:justify-start">
      
          <!-- On boucle sur notre tableau (qui contient 1 ou 2 éléments) -->
          <VedetteCard 
            v-for="v in vedettes" 
            :key="v.id" 
            :track="v" 
          />

          <!-- Optionnel : Squelette de chargement si vide -->
          <div v-if="vedettes.length === 0" class="text-gray-500 italic">
            Recherche des pépites...
          </div>

        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Star as StarIcon, Play as PlayIcon } from 'lucide-vue-next'
import HomeHeader from '../components/HomeHeader.vue'
import MusiqueBar from '../components/MusiqueBar.vue'
import SearchBar from '../components/SearchBar.vue'
import SearchResults from '../components/SearchResults.vue'
import VedetteCard from '../components/VedetteCard.vue'
import type { Musique, Vedette } from '@/types'
import {apihost} from '@/utils/api'
import { musicState } from '@/stores/musics'

const router = useRouter()
const searchQuery = ref('')
const musicStore = musicState()

// 1. On crée une variable réactive pour stocker les titres de l'API
const recentTracks = ref([])

// 2. Fonction pour appeler ton API
async function fetchRecentTracks() {
  try {
    const response = await fetch(`${apihost}/sons/recent?limit=7`)
    if (!response.ok) throw new Error('Erreur réseau')
    
    const data = await response.json()
    recentTracks.value = data // On remplit notre variable
    musicStore.setQueue(data)
  } catch (error) {
    console.error("Impossible de charger les musiques :", error)
  }
}
const readTrack = ref<Musique | null>(null)

const vedettes = ref([])
async function fetchVedettes() {
  try {
    const response = await fetch(`${apihost}/sons/vedettes`)
    if (!response.ok) throw new Error('Erreur réseau')
    
    const data = await response.json()
    vedettes.value = data

  } catch (error) {
    console.error("Impossible de charger les vedettes :", error)
  }
}

function onSearchSelect(track: Musique) {
  searchQuery.value = ''
}

onMounted(async () => {
  await fetchRecentTracks()
  await fetchVedettes()
})
</script>