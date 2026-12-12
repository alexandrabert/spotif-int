<template>
  <div 
    v-if="storemusic.currentTrack"
    class="vt-player relative z-10 mx-auto w-full bg-surface/80 backdrop-blur-md rounded-[1.5rem] flex items-center justify-between gap-3 py-2 px-3 shadow-2xl cursor-pointer" 
    @click="storemusic.toggleTrackButton(storemusic.currentTrack)"
  >
    <!-- 1. INFOS TITRE (Gauche) -->
    <div class="flex items-center gap-3 overflow-hidden flex-1 min-w-0">
      <div class="vt-cover relative w-14 h-14 shrink-0">
        <Transition name="crossfade">
          <img 
            :key="storemusic.currentTrack.id"
            :src="mediaUrl(storemusic.currentTrack.cover) || '/logos/inconnu.svg'" 
            alt=""
            class="absolute inset-0 w-14 h-14 rounded-xl object-cover shadow-md" 
          />
        </Transition>
      </div>
      
      <Transition name="text-fade" mode="out-in">
        <div :key="storemusic.currentTrack.id" class="flex flex-col truncate">
          <span class="vt-title txt-s font-bold text-white truncate">
            {{ storemusic.currentTrack.titre }}
          </span>
          <span class="vt-artist txt-xs text-gris-clair truncate">
            {{ orgName }}
          </span>
        </div>
      </Transition>
    </div>

    <!-- 2. CONTRÔLES (Droite) -->
    <div class="flex items-center gap-4 pr-5">
      <!--<button
        @click.stop="storemusic.playPreviousTrack()"
        :disabled="!storemusic.hasPreviousTrack"
        :class="storemusic.hasPreviousTrack ? 'text-white' : 'text-gris-clair'"
        class="p-1 transition-transform"
      >
        <SkipBackIcon class="w-5 h-5 fill-current" />
      </button>
      -->
      <button 
        @click.stop="storemusic.togglePlayButton(storemusic.currentTrack)" 
        :aria-label="storemusic.isPlaying ? 'Pause' : 'Lecture'"
        class="vt-play p-2.5 bg-white rounded-full transition-transform "
      >
        <Transition name="icon-pop" mode="out-in">
          <PauseIcon v-if="storemusic.isPlaying" class="w-5 h-5 text-black fill-gris-fonce" />
          <PlayIcon v-else class="w-5 h-5 text-black fill-gris-fonce" />
        </Transition>
      </button>

      <button
        @click.stop="storemusic.playNextTrack()"
        aria-label="Musique suivante"
        :disabled="!storemusic.hasNextTrack"
        :class="storemusic.hasNextTrack ? 'text-white' : 'text-gris-clair'"
        class="vt-next p-1 transition-transform"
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