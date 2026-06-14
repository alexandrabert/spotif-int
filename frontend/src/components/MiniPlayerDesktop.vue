<template>
  <div v-if="store.currentTrack" class="flex flex-col gap-2">
    <!-- Bouton Vidéo -->
    <a 
      v-if="store.currentTrack.lien_ext"
      :href="store.currentTrack.lien_ext" 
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
        :src="track.cover || track.organisation?.logo || '/logos/default.png'" 
        class="w-full h-full object-cover transition-transform duration-250 hover:scale-115" 
        :class="!track.cover ? 'p-5 object-contain opacity-50' : ''"
      />
      <!-- Overlay Textuel Bas -->
      <div class="absolute bottom-0 w-full bg-gradient-to-t from-black/90 via-black/40 to-transparent p-4">
        <p class="font-bold text-sm text-white truncate">{{ track.titre }}</p>
        <p class="text-[12px] text-gray-400 font-bold tracking-widest truncate">
          {{ orgName }}
        </p>
      </div>
    </div>

    <!-- Stats et Interactions -->
    <div class="flex items-center justify-between text-gray-400 px-1">
      <div class="flex items-center gap-1.5 text-xs font-bold">
        <span class="text-gray-300">{{ track.vues }}</span>
        <EyeIcon class="w-4 h-4" />
      </div>
      <div class="flex items-center gap-4">
        <button @click="store.toggleLike(track.id)" class="active:scale-115 transition-transform hover:stroke-white">
          <HeartIcon class="w-5 h-5" :class="store.isLiked(track.id) ? 'fill-white stroke-white' : 'stroke-gray-500'" />
        </button>
        <button class="hover:text-white"><MoreVerticalIcon class="w-5 h-5" /></button>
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
      <button class="hover:text-white transition-colors"><SkipBackIcon class="w-6 h-6 fill-current" /></button>
      
      <button 
        @click="store.isPlaying = !store.isPlaying" 
        class="w-12 h-12 rounded-full flex items-center justify-center shadow-lg"
        :class="store.isPlaying ? 'bg-gradient-to-r from-[#2566EB] to-[#22CBEE]' : 'bg-white'"
      >
        <PauseIcon v-if="store.isPlaying" class="w-5 h-5 text-white fill-current" />
        <PlayIcon v-else class="w-5 h-5 text-blue-600 fill-current ml-0.5" />
      </button>

      <button class="hover:text-white transition-colors"><SkipForwardIcon class="w-6 h-6 fill-current" /></button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useMusicStore } from '../stores/musicStore'
import { 
  Play as PlayIcon, Pause as PauseIcon, SkipBack as SkipBackIcon, 
  SkipForward as SkipForwardIcon, Eye as EyeIcon, Heart as HeartIcon, 
  MoreVertical as MoreVerticalIcon 
} from 'lucide-vue-next'
import { ref, onMounted } from 'vue'
import type { Musique } from '@/types'
import {apihost} from '@/utils/api'

const props = defineProps<{
  track: Musique
}>()

const orgName = ref('Inconnu') // Valeur par défaut au cas où l'API échoue

async function getOrganisationName() {
  try {
    const response = await fetch(`${apihost}/organisations/${props.track.organisation_id}`)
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

const store = useMusicStore()
</script>