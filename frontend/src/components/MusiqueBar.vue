<template>
  <div class="flex items-center justify-between group py-1">
    
    <!-- Zone de clic principale : Ouvre le lecteur PLEIN ÉCRAN -->
    <div 
      class="flex items-center gap-3 flex-1 cursor-pointer overflow-hidden" 
      @click="store.openAndPlayTrack(track as any)" 
    >
      <img 
        :src="track.cover || track.organisation?.logo || '/logos/default.png'" 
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
      <!-- Compteur de likes (La BDD utilise "liked" au lieu de "likes") -->
      <div class="flex items-center gap-1">
        <span class="text-xs font-medium">{{ track.liked || 0 }}</span>
        <button @click.stop="store.toggleLike(track.id)">
            <HeartIcon 
            class="w-5 h-5 transition-colors" 
            :class="store.isLiked(track.id) ? 'fill-current' : ''" 
            />
        </button>
      </div>
      
      <!-- Petit bouton rond : MINI LECTEUR uniquement (Play/Pause) -->
      <button 
        @click.stop="store.toggleTrackPlay(track)" 
        class="bg-[#242424] rounded-full p-3.5 text-white hover:bg-[#333] transition-all active:scale-90"
      >
         <PauseIcon 
            v-if="isCurrent && store.isPlaying" 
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
import { useMusicStore } from '../stores/musicStore' 
import type { Musique } from '@/types'
import {apihost} from '@/utils/api'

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

const store = useMusicStore()

// Est-ce que cette musique est celle chargée dans le lecteur ?
const isCurrent = computed(() => store.currentTrack?.id === props.track.id)
</script>