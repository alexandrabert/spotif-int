<!-- src/components/PlayerFull.vue -->
<template>
  <div class="fixed inset-0 z-[100] bg-[#121212] text-white flex flex-col p-8 h-[100dvh]">
    
    <!-- En-tête : Flèche bas, Tag vidéo, Menu -->
    <header class="flex items-center justify-between mt-2 mb-4">
      <button @click="musicStore.toggleTrackButton(currentTrack)" class="p-2 -ml-2">
        <ChevronDown class="w-8 h-8 text-white" />
      </button>

      <!-- Badge "Regarder la vidéo" (présent sur la maquette 10) -->
      <a 
        v-if="currentTrack.lien_ext"
        :href="currentTrack.lien_ext" 
        target="_blank"
        class="flex items-center gap-2 bg-[#2A2A2A] hover:bg-[#333] transition-colors rounded-full px-2 py-1 text-[12px] font-bold w-max mx-auto mb-1"
      >
        <div class="bg-red-600 rounded-full p-1">
          <Play class="w-3 h-3 text-white fill-current" />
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
        :src="currentTrack?.cover || '/logos/inconnu.png'" 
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
          <HeartButton
            :track="currentTrack"
          />
    </div>

    <!-- Barre de progression -->
    <div class="mb-4">
      <AudioProgressBar 
        :currentTime="musicStore.currentTime"
        :duration="musicStore.duration"
        :progress="(musicStore.currentTime / musicStore.duration) * 100"
        @seek="musicStore.seek"
      />
    </div>

    <!-- Contrôles (Précédent, Play/Pause, Suivant) -->
    <div class="flex items-center justify-center gap-10 flex-1">
      <button
        @click="musicStore.playPreviousTrack()"
        :disabled="!musicStore.hasPreviousTrack"
        :class="musicStore.hasPreviousTrack ? 'text-white' : 'text-gray-500'"
        class="transition-colors"
      >
        <SkipBack class="w-8 h-8 fill-current" />
      </button>

      <!-- Gros bouton Play/Pause avec le gradient -->
      <button 
        @click="musicStore.togglePlayButton(musicStore.currentTrack)" 
        class="w-16 h-16 rounded-full flex items-center justify-center bg-gradient-to-r from-[#2566EB] to-[#22CBEE] shadow-l shadow-blue-500/20"
      >
        <!-- On utilise l'état global isPlaying du store -->
        <Pause v-if="musicStore.isPlaying" class="w-8 h-8 text-white fill-current" />
        <Play v-else class="w-8 h-8 text-white fill-current ml-1" />
      </button>

      <button
        @click="musicStore.playNextTrack()"
        :disabled="!musicStore.hasNextTrack"
        :class="musicStore.hasNextTrack ? 'text-white' : 'text-gray-500'"
        class="transition-colors"
      >
        <SkipForward class="w-8 h-8 fill-current" />
      </button>
    </div>

  </div>newTrack.audio_url
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { 
  ChevronDown, 
  MoreHorizontal, 
  Play, 
  Pause,
  Eye,
  SkipBack,
  SkipForward,
} from 'lucide-vue-next'
import HeartButton from "@/components/HeartButton.vue"
import AudioProgressBar from '@/components/audioProgressBar.vue'
import type { Musique } from '@/types'
import {apihost} from '@/utils/api'
import { musicState } from '../stores/musics'
const musicStore = musicState() 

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