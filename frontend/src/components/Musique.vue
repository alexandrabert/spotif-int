<template>
  <div class="flex items-center justify-between group py-1">
    
    <!-- Zone de clic principale : Ouvre le lecteur PLEIN ÉCRAN -->
    <div 
      class="flex items-center gap-3 flex-1 cursor-pointer overflow-hidden" 
      @click="store.openAndPlayTrack(track)"
    >
      <!-- Image de couverture -->
      <img 
        :src="track.cover || store.getLogoById(track.auteur)" 
        
        class="w-15 h-15 rounded-xl aspect-square object-cover bg-[#1a1a1a]"
        :class="!track.cover ? 'p-1 object-contain' : 'object-cover'"
        />
      
      <!-- Titre et Auteur -->
      <div class="flex flex-col truncate">
        <span 
          class="font-bold text-base transition-colors text-white truncate"
        >
          {{ track.titre }}
        </span>
        <span class="text-sm text-gray-400 truncate">Par {{ store.getNomByOrgId(props.track.auteur) }}</span>
      </div>
    </div>
    
    <!-- Zone de droite : Likes et Petit Bouton Play -->
    <div class="flex items-center gap-4 text-gray-400">
      <!-- Compteur de likes -->
      <div class="flex items-center gap-1">
        <span class="text-xs font-medium">{{ track.likes }}</span>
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
import { computed } from 'vue'
import { useMusicStore, type Musique } from '../stores/musicStore'
import { Play as PlayIcon, Pause as PauseIcon, Heart as HeartIcon } from 'lucide-vue-next'

const props = defineProps<{
  track: Musique
}>()

const store = useMusicStore()


// Est-ce que cette musique est celle chargée dans le lecteur ?
const isCurrent = computed(() => store.currentTrack?.id === props.track.id)
</script>