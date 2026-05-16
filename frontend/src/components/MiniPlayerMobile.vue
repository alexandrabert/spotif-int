<template>
  <div 
    class="bg-[#2A2A2A] opacity-98 rounded-4xl flex items-center justify-between p-3 shadow-lg cursor-pointer" 
    @click="store.toggleFullScreen()"
  >
    <!-- 1. INFOS TITRE (Gauche) -->
    <div class="flex items-center gap-2 overflow-hidden flex-1">
      <!-- Image : soit la cover, soit le logo de l'organisation -->
      <img 
        :src="store.currentTrack.cover || store.getLogoById(store.currentTrack.auteur)" 
        class="w-15 h-15 rounded-3xl aspect-square object-cover" 
        :class="!store.currentTrack.cover ? 'p-1 object-contain' : ''"
      />
      
      <div class="flex flex-col truncate">
        <span class="text-m font-bold text-white truncate">
          {{ store.currentTrack.titre }}
        </span>
        <span class="text-s text-gray-400 truncate">
          Par {{ store.getNomByOrgId(store.currentTrack.auteur) }}
        </span>
      </div>
    </div>

    <!-- 2. CONTRÔLES (Droite) -->
    <div class="flex items-center gap-2 pr-4">
      <button @click.stop class="p-1">
        <SkipBackIcon class="w-5 h-5 text-white fill-current" />
      </button>
      
      <button 
        @click.stop="store.isPlaying = !store.isPlaying" 
        class="p-2 transition-transform active:scale-90"
      >
        <PauseIcon v-if="store.isPlaying" class="w-5 h-5 text-white fill-white" />
        <PlayIcon v-else class="w-5 h-5 text-white fill-white" />
      </button>

      <button @click.stop class="p-1">
        <SkipForwardIcon class="w-5 h-5 text-white fill-current" />
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useMusicStore } from '../stores/musicStore'
import { SkipBack as SkipBackIcon, SkipForward as SkipForwardIcon, Play as PlayIcon, Pause as PauseIcon } from 'lucide-vue-next'

const store = useMusicStore()
</script>