<template>
  <div 
    v-if="storemusic.currentTrack"
    class="relative z-10 mx-auto w-full bg-[#2A2A2A]/95 backdrop-blur-md rounded-3xl flex items-center justify-between p-3 shadow-2xl cursor-pointer" 
    @click="storemusic.toggleTrackButton(storemusic.currentTrack)"
  >
    <!-- 1. INFOS TITRE (Gauche) -->
    <div class="flex items-center gap-3 overflow-hidden flex-1">
      <img 
        :src="mediaUrl(storemusic.currentTrack.cover) || '/logos/inconnu.png'" 
        class="w-12 h-12 rounded-xl aspect-square object-cover shadow-md" 
      />
      
      <div class="flex flex-col truncate">
        <span class="text-sm font-bold text-white truncate">
          {{ storemusic.currentTrack.titre }}
        </span>
        <span class="text-xs text-gray-400 truncate">
          {{ orgName }}
        </span>
      </div>
    </div>

    <!-- 2. CONTRÔLES (Droite) -->
    <div class="flex items-center gap-4 pr-5">
      <!--<button
        @click.stop="storemusic.playPreviousTrack()"
        :disabled="!storemusic.hasPreviousTrack"
        :class="storemusic.hasPreviousTrack ? 'text-white' : 'text-gray-500'"
        class="p-1 hover:scale-110 transition-transform"
      >
        <SkipBackIcon class="w-5 h-5 fill-current" />
      </button>
      -->
      <button 
        @click.stop="storemusic.togglePlayButton(storemusic.currentTrack)" 
        class="p-2.5 bg-white rounded-full transition-transform active:scale-95"
      >
        <PauseIcon v-if="storemusic.isPlaying" class="w-5 h-5 text-black fill-[#242424]" />
        <PlayIcon v-else class="w-5 h-5 text-black fill-[#242424]" />
      </button>

      <button
        @click.stop="storemusic.playNextTrack()"
        :disabled="!storemusic.hasNextTrack"
        :class="storemusic.hasNextTrack ? 'text-white' : 'text-gray-500'"
        class="p-1 hover:scale-110 transition-transform"
      >
        <SkipForwardIcon class="w-5 h-5 fill-current" />
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { mediaUrl } from '@/utils/api'
import { ref, watch } from 'vue'
import { musicState } from '../stores/musics' 
import { getOrganisation } from '@/utils/organisations'
import { SkipBack as SkipBackIcon, SkipForward as SkipForwardIcon, Play as PlayIcon, Pause as PauseIcon } from 'lucide-vue-next'

const storemusic = musicState()
const orgName = ref('Chargement...')

// Fonction pour charger le nom de l'organisation
async function fetchOrgName(orgId: number) {
  try {
    const data = await getOrganisation(orgId)
    orgName.value = data.nom
  } catch {
    orgName.value = 'Inconnu'
  }
}

// On observe le changement de musique dans le store
watch(() => storemusic.currentTrack, (newTrack) => {
  if (newTrack) {
    fetchOrgName(newTrack.organisation_id)
  }
}, { immediate: true })
</script>