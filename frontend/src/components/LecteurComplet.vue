<!-- src/components/PlayerFull.vue -->
<template>
  <div class="fixed inset-0 z-[100] bg-[#121212] text-white flex flex-col p-8 h-[100dvh]">
    
    <!-- En-tête : Flèche bas, Tag vidéo, Menu -->
    <header class="flex items-center justify-between mt-2 mb-4">
      <button @click="toggleFullScreen()" class="p-2 -ml-2">
        <ChevronDown class="w-8 h-8 text-white" />
      </button>

      <!-- Badge "Regarder la vidéo" (présent sur la maquette 10) -->
      <a 
        v-if="store.currentTrack.lien_ext"
        :href="store.currentTrack.lien_ext" 
        target="_blank"
        class="flex items-center gap-2 bg-[#2A2A2A] hover:bg-[#333] transition-colors rounded-full px-2 py-1 text-[12px] font-bold w-max mx-auto mb-1"
      >
        <div class="bg-red-600 rounded-full p-1">
          <PlayIcon class="w-3 h-3 text-white fill-current" />
        </div>
        Regarder la vidéo
      </a>

      <button class="p-2 -mr-2">
        <MoreHorizontal class="w-6 h-6 text-white" />
      </button>
    </header>

    <!-- Grande Pochette -->
    <div class="w-full aspect-square bg-[#282828] rounded-2xl overflow-hidden shadow-2xl my-4">
      <img 
        v-if="currentTrack" 
        :src="currentTrack?.cover || getLogoById(currentTrack?.auteur)" 
        class="w-full h-full object-cover"
      />
    </div>

    <!-- Informations du titre -->
    <div class="flex items-center justify-between my-4 ">
      <div class="flex flex-col gap-2">
        <h2 class="text-xl font-bold text-white">{{ currentTrack?.titre }}</h2>
        <p class="text-l text-gray-400">{{ orgName }}</p>
        <!-- Vues (avec icône oeil) -->
        <div class="flex items-center gap-2 mt-1 text-gray-500">
          <span class="text-m">{{ currentTrack?.vues }}</span>
          <Eye class="w-4 h-4" />
        </div>
      </div>
      <button @click="toggleLike(currentTrack.id)" class="active:scale-115 transition-transform hover:stroke-white">
        <Heart class="w-6 h-6 text-white" :class="isLiked(currentTrack?.id) ? 'fill-white stroke-white' : 'stroke-gray-500'"/>
      </button>
    </div>

    <!-- Barre de progression -->
    <div class="flex flex-col mb-4">
      <div class="relative w-full h-1 bg-gray-600 rounded-full overflow-hidden mb-2">
        <!-- Remplissage dynamique (statique à 40% pour l'instant) -->
        <div class="absolute top-0 left-0 h-full bg-white w-[40%] rounded-full"></div>
      </div>
      <div class="flex justify-between text-xs text-gray-400 font-medium">
        <span>1:15</span>
        <span>3:32</span>
      </div>
    </div>

    <!-- Contrôles (Précédent, Play/Pause, Suivant) -->
    <div class="flex items-center justify-center gap-10 flex-1">
      <button>
        <SkipBack class="w-8 h-8 text-white fill-current" />
      </button>

      <!-- Gros bouton Play/Pause avec le gradient -->
      <button 
        @click="store.isPlaying = !store.isPlaying"
        class="w-16 h-16 rounded-full flex items-center justify-center bg-gradient-to-r from-[#2566EB] to-[#22CBEE] shadow-l shadow-blue-500/20 "
      >
        <Pause v-if="store.isPlaying" class="w-8 h-8 text-white fill-current" />
        <Play v-else class="w-8 h-8 text-white fill-current ml-1" />
      </button>

      <button>
        <SkipForward class="w-8 h-8 text-white fill-current" />
      </button>
    </div>

  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { 
  ChevronDown, 
  MoreHorizontal, 
  Play, 
  Pause,
  Heart,
  Eye,
  SkipBack,
  SkipForward,
  PlayIcon
} from 'lucide-vue-next'
import type { Musique } from '@/types'
import {apihost} from '@/utils/api'

const props = defineProps<{
  currentTrack: Musique;
}>();
const orgName = ref('Inconnu') // Valeur par défaut au cas où l'API échoue

async function getOrganisationName() {
  try {
    const response = await fetch(`${apihost}/organisations/${props.currentTrack.organisation_id}`)
    if (!response.ok) throw new Error('Erreur réseau')
    const data = await response.json()
    orgName.value = data.nom // On met à jour la variable réactive
  } catch (error) {
    orgName.value = 'Inconnu'
  }
}


onMounted(() => {
  getOrganisationName()
})

</script>