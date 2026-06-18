<template>
  <div v-if="currentTrack" class="flex flex-col gap-2">
    <!-- Bouton Vidéo -->
    <a 
      v-if="currentTrack.lien_ext"
      :href="currentTrack.lien_ext" 
      target="_blank"
      class="flex items-center gap-2 bg-[#2A2A2A] hover:bg-[#333] transition-colors rounded-full px-2 py-1 text-[10px] font-bold w-max mx-auto mb-1"
    >
      <div class="bg-red-600 rounded-full p-0.5">
        <PlayIcon class="w-2.5 h-2.5 text-white fill-current" />
      </div>
      Regarder la vidéo
    </a>

    <!-- Pochette -->
    <div class="relative w-full aspect-square rounded-2xl overflow-hidden bg-[#242424] shadow-l border border-white/5">
      <img 
        :src="currentTrack.cover || '/logos/default.png'" 
        class="w-full h-full object-cover transition-transform duration-250 hover:scale-115" 
        :class="!currentTrack.cover ? 'p-5 object-contain opacity-50' : ''"
      />
      <!-- Overlay Textuel Bas -->
      <div class="absolute bottom-0 w-full bg-gradient-to-t from-black/90 via-black/40 to-transparent p-4">
        <p class="font-bold text-sm text-white truncate">{{ currentTrack.titre }}</p>
        <p class="text-[12px] text-gray-400 font-bold tracking-widest truncate">
          {{ orgName }}
        </p>
      </div>
    </div>

    <!-- Stats et Interactions -->
    <div class="flex items-center justify-between text-gray-400 px-1">
      <div class="flex items-center gap-1.5 text-xs font-bold">
        <span class="text-gray-300">{{ currentTrack.vues }}</span>
        <Eye class="w-4 h-4" />
      </div>
      <div class="flex items-center gap-4">
        <HeartButton
            :track="currentTrack"
        />
      </div>
    </div>

    <!-- Barre de progression -->
    <div class="flex flex-col gap-1.5 mt-1 px-1">
      <div class="w-full h-1 bg-gray-800 rounded-full overflow-hidden cursor-pointer group">
        <div class="h-full bg-white group-hover:bg-blue-400 w-[40%] rounded-full transition-colors"></div>
      </div>
      <div class="flex justify-between text-[9px] font-black text-gray-600 uppercase tracking-tighter">
        <span>2:30</span>
        <span>3:32</span>
      </div>
    </div>

    <!-- Contrôles principaux -->
    <div class="flex items-center justify-center gap-8 mt-2">
      <button class="hover:text-white transition-colors">
        <SkipBack class="w-6 h-6 fill-current" /></button>
      
      <button 
        @click="musicStore.isPlaying = !musicStore.isPlaying" 
        class="w-12 h-12 rounded-full flex items-center justify-center shadow-lg"
        :class="musicStore.isPlaying ? 'bg-gradient-to-r from-[#2566EB] to-[#22CBEE]' : 'bg-white'"
      >
        <Pause v-if="musicStore.isPlaying" class="w-5 h-5 text-white fill-current" />
        <Play v-else class="w-5 h-5 text-blue-600 fill-current ml-0.5" />
      </button>

      <button class="hover:text-white transition-colors">
        <SkipForward class="w-6 h-6 fill-current" /></button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import {
  Play, 
  Pause,
  Eye,
  SkipBack,
  SkipForward,
  PlayIcon
} from 'lucide-vue-next'
import HeartButton from "@/components/HeartButton.vue"
import type { Musique } from '@/types'
import {apihost} from '@/utils/api'
import { musicState } from '../stores/musics'
const musicStore = musicState() 

const props = defineProps<{
  currentTrack?: Musique;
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