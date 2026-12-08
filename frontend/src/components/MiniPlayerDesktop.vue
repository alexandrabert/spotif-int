<template>
  <div v-if="currentTrack" class="flex flex-col gap-2">
    <!-- Bouton Vidéo -->
    <a 
      v-if="currentTrack.lien_ext"
      :href="currentTrack.lien_ext" 
      target="_blank"
      rel="noopener noreferrer"
      class="flex items-center gap-2 bg-[#2A2A2A] hover:bg-[#333] transition-colors rounded-full px-2 py-1 text-[10px] font-bold w-max mx-auto mb-1"
    >
      <div class="bg-red-600 rounded-full p-0.5">
        <PlayIcon class="w-2.5 h-2.5 text-white fill-current" />
      </div>
      {{ externalLinkLabel(currentTrack.lien_ext) }}
    </a>

    <!-- Pochette -->
    <div class="relative w-full aspect-square rounded-2xl overflow-hidden">
      <Transition :name="direction === 'next' ? 'cover-next' : 'cover-prev'">
        <img 
          :key="currentTrack.id"
          :src="mediaUrl(currentTrack.cover) || '/logos/inconnu.svg'" 
          alt=""
          class="absolute inset-0 w-full h-full object-cover transition-transform duration-500 ease-out hover:scale-110" 
          :class="!currentTrack.cover ? 'p-5 object-contain opacity-50' : ''"
        />
      </Transition>
      <!-- Overlay Textuel Bas -->
      <div class="absolute bottom-0 w-full bg-gradient-to-t from-black/90 via-black/40 to-transparent p-4">
        <Transition name="text-fade" mode="out-in">
          <div :key="currentTrack.id">
            <p class="font-bold text-sm text-white truncate">{{ currentTrack.titre }}</p>
            <p class="text-[12px] text-gray-400 font-bold tracking-widest truncate">
              {{ orgName }}
            </p>
          </div>
        </Transition>
      </div>
    </div>

    <!-- Interactions, puis les vues en dessous -->
    <div class="flex flex-col items-end gap-1 text-gray-400 px-1">
      <div class="flex items-center gap-2">
        <HeartButton
            :track="currentTrack"
        />
        <TrackMenu :track="currentTrack" icon-class="w-5 h-5" button-class="p-1.5 -mr-1.5 text-gray-400 hover:text-white transition-colors" />
      </div>
      <div class="flex items-center gap-1.5 text-xs font-bold">
        <span class="text-gray-300">{{ currentTrack.vues }}</span>
        <Eye class="w-4 h-4" />
      </div>
    </div>

    <!-- Barre de progression -->
    <div class="mt-1 px-1">
      <AudioProgressBar 
        :currentTime="musicStore.currentTime"
        :duration="musicStore.duration"
        :progress="musicStore.progress"
        @seek="musicStore.seek"
      />
    </div>

    <!-- Contrôles (Précédent, Play/Pause, Suivant) -->
    <div class="flex items-center justify-center gap-8 mt-2">
      <button
        @click="musicStore.playPreviousTrack()"
        aria-label="Son précédent"
        :disabled="!musicStore.hasPreviousTrack"
        :class="musicStore.hasPreviousTrack ? 'text-white' : 'text-gray-500'"
        class="transition-colors"
      >
        <SkipBack class="w-6 h-6 fill-current" />
      </button>

      <!-- Gros bouton Play/Pause avec le gradient -->
      <button 
        @click="musicStore.togglePlayButton(musicStore.currentTrack)" 
        :aria-label="musicStore.isPlaying ? 'Pause' : 'Lecture'"
        class="w-12 h-12 rounded-full flex items-center justify-center bg-gradient-to-r from-[#2566EB] to-[#22CBEE] shadow-l shadow-blue-500/20 transition-transform hover:scale-105 active:scale-90"
      >
        <!-- On utilise l'état global isPlaying du store -->
        <Transition name="icon-pop" mode="out-in">
          <Pause v-if="musicStore.isPlaying" class="w-5 h-5 text-white fill-current" />
          <Play v-else class="w-5 h-5 text-white fill-current ml-0.5" />
        </Transition>
      </button>

      <button
        @click="musicStore.playNextTrack()"
        aria-label="Son suivant"
        :disabled="!musicStore.hasNextTrack"
        :class="musicStore.hasNextTrack ? 'text-white' : 'text-gray-500'"
        class="transition-colors"
      >
        <SkipForward class="w-6 h-6 fill-current" />
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { mediaUrl } from '@/utils/api'
import { getOrganisation } from '@/utils/organisations'
import { ref, watch } from 'vue'
import {
  Play, 
  Pause,
  Eye,
  SkipBack,
  SkipForward,
  PlayIcon
} from 'lucide-vue-next'
import HeartButton from "@/components/HeartButton.vue"
import TrackMenu from "@/components/TrackMenu.vue"
import { useTrackDirection } from '@/utils/trackTransition'
import { externalLinkLabel } from '@/utils/links'
import AudioProgressBar from "@/components/audioProgressBar.vue"
import type { Musique } from '@/types'
import { musicState } from '../stores/musics'
const musicStore = musicState() 

const props = defineProps<{
  currentTrack: Musique;
}>();
const direction = useTrackDirection()

// Le nom suit le son en cours (avant : chargé une seule fois, faux après « suivant »)
const orgName = ref('')
watch(
  () => props.currentTrack.organisation_id,
  async (orgId) => {
    try {
      orgName.value = (await getOrganisation(orgId)).nom
    } catch {
      orgName.value = 'Inconnu'
    }
  },
  { immediate: true },
)
</script>