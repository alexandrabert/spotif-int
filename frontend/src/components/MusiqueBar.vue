<template>
  <div class="flex items-center justify-between group py-1 px-2 -mx-2 rounded-2xl transition-colors duration-200 hover:bg-white/[0.04]">
    
    <!-- Zone de clic principale : Ouvre le lecteur PLEIN ÉCRAN -->
    <div 
      class="flex items-center gap-3 flex-1 cursor-pointer overflow-hidden transition-transform duration-150 active:scale-[0.98]" 
      @click="storemusic.toggleTrackButton(track, queue, source)" 
    >
      <div class="relative w-15 h-15 shrink-0">
        <img 
          :src="mediaUrl(track.cover) || '/logos/inconnu.svg'" 
          alt=""
          class="w-15 h-15 rounded-xl aspect-square object-cover bg-[#1a1a1a] transition-transform duration-300 group-hover:scale-[1.04]"
          :class="!track.cover ? 'p-1 object-contain' : 'object-cover'"
        />
        <!-- Son en cours : petit égaliseur animé (figé en pause) -->
        <Transition name="crossfade">
          <div v-if="isCurrent" class="absolute inset-0 rounded-xl bg-black/50 flex items-end justify-center gap-[3px] pb-3" aria-hidden="true">
            <span v-for="bar in 3" :key="bar" class="eq-bar" :class="{ 'eq-bar--paused': !storemusic.isPlaying }" :style="{ animationDelay: `${bar * -0.25}s` }" />
          </div>
        </Transition>
      </div>
      
      <div class="flex flex-col truncate">
        <span 
          class="font-bold text-base transition-colors duration-300 truncate"
          :class="isCurrent ? 'text-[#22CBEE]' : 'text-white'"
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
        @click.stop="storemusic.togglePlayButton(track, queue, source)" 
        :class="isCurrent ? 'bg-white text-[#242424] hover:bg-gray-200' : 'bg-[#242424] text-white hover:bg-[#333]'"
        class="rounded-full p-3 transition-all duration-200 hover:scale-105 active:scale-90"
        :aria-label="isCurrent && storemusic.isPlaying ? 'Pause' : `Écouter ${track.titre}`"
      >
        <Transition name="icon-pop" mode="out-in">
          <PauseIcon 
            v-if="isCurrent && storemusic.isPlaying" 
            class="w-5 h-5 fill-current" 
          />
          <PlayIcon 
            v-else 
            class="w-5 h-5 fill-current" 
          />
        </Transition>
      </button>
    </div>

  </div>
</template>

<script setup lang="ts">
import { mediaUrl } from '@/utils/api'
import { getOrganisation } from '@/utils/organisations'
import { computed, onMounted, ref } from 'vue'
import { Play as PlayIcon, Pause as PauseIcon, Heart as HeartIcon } from 'lucide-vue-next'
// On garde le store uniquement pour les actions de lecture (Play, Pause, Like)
import HeartButton from './HeartButton.vue'
import { musicState } from '../stores/musics' 
import { musicLikeStore } from '../stores/likes' 
import type { Musique, Organisation } from '@/types'

const storemusic = musicState()
const storelike = musicLikeStore()

const props = defineProps<{
  track: Musique // On utilise le modèle de la base de données
  // Liste dont fait partie le son : la lecture enchaîne sur ses voisins, et seulement eux
  queue?: Musique[]
  source?: string
}>()
const orgName = ref('Inconnu') // Valeur par défaut au cas où l'API échoue

async function getOrganisationName() {
  try {
    const data = await getOrganisation(props.track.organisation_id)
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

<style scoped>
.eq-bar {
  width: 4px;
  height: 18px;
  border-radius: 2px;
  background: linear-gradient(to top, #2566eb, #22cbee);
  transform-origin: bottom;
  animation: eq 0.9s ease-in-out infinite alternate;
}
.eq-bar--paused {
  animation-play-state: paused;
}
@keyframes eq {
  from { transform: scaleY(0.25); }
  to { transform: scaleY(1); }
}
@media (prefers-reduced-motion: reduce) {
  .eq-bar { animation: none; transform: scaleY(0.6); }
}
</style>
