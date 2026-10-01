<template>
  <div class="flex items-center justify-between group py-1">
    
    <!-- Zone de clic principale : Ouvre le lecteur PLEIN ÉCRAN -->
    <div 
      class="flex items-center gap-3 flex-1 cursor-pointer overflow-hidden" 
      @click="storemusic.toggleTrackButton(track as any)" 
    >
      <img 
        :src="track.cover || '/logos/inconnu.png'" 
        class="w-15 h-15 rounded-xl aspect-square object-cover bg-[#1a1a1a]"
        :class="!track.cover ? 'p-1 object-contain' : 'object-cover'"
        />
      
      <div class="flex flex-col truncate">
        <span 
          class="font-bold text-base transition-colors text-white truncate"
        >
          {{ track.titre }}
        </span>
        <!-- Utilise le nom de l'organisation liée depuis la DB -->
        <span class="text-sm text-gray-400 truncate">
          Par {{ orgName }}
        </span> 
      </div>
    </div>
    
    <!-- Zone de droite : Likes et Petit Bouton Play -->
    <div class="flex items-center gap-4 text-gray-400">
      <!-- Compteur de likes -->
      <div class="flex items-center gap-1">
        <HeartButton
          :track="track"
        />
      </div>
      
      <!-- Petit bouton rond : MINI LECTEUR uniquement (Play/Pause) -->
      <button 
        @click.stop="storemusic.togglePlayButton(track as any)" 
        :class="isCurrent ? 'bg-white text-[#242424] hover:bg-gray-200' : 'bg-[#242424] text-white hover:bg-[#333]'"
        class="rounded-full p-3 transition-all active:scale-95"
      >
         <PauseIcon 
            v-if="isCurrent && storemusic.isPlaying" 
            class="w-5 h-5 fill-current" 
         />
         <PlayIcon 
            v-else 
            class="w-5 h-5 fill-current" 
         />
      </button>
    </div>

  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { Play as PlayIcon, Pause as PauseIcon, Heart as HeartIcon } from 'lucide-vue-next'
// On garde le store uniquement pour les actions de lecture (Play, Pause, Like)
import HeartButton from './HeartButton.vue'
import { musicState } from '../stores/musics' 
import { musicLikeStore } from '../stores/likes' 
import type { Musique, Organisation } from '@/types'
import {apihost} from '@/utils/api'

const storemusic = musicState()
const storelike = musicLikeStore()

const props = defineProps<{
  track: Musique // On utilise le modèle de la base de données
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


// Est-ce que cette musique est celle chargée dans le lecteur ?
const isCurrent = computed(() => storemusic.currentTrack?.id === props.track.id)
</script>