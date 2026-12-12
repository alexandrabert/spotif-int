<!-- Ligne de musique avec lecture : accueil, catégories, playlists, aléatoire, recherche -->
<template>
  <MusiqueLigne
    :track="track"
    :highlight="isCurrent"
    :compact="compact"
    clickable
    @open="storemusic.toggleTrackButton(track, queue, source)"
  >
    <template #cover>
      <!-- Musique en cours : cover assombrie, égaliseur blanc seulement pendant la lecture -->
      <Transition name="crossfade">
        <span v-if="isCurrent" class="absolute inset-0 rounded-xl bg-black/50 flex items-end justify-center gap-[3px] pb-3" aria-hidden="true">
          <Transition name="crossfade">
            <span v-if="storemusic.isPlaying" class="flex items-end gap-[3px]">
              <span v-for="bar in 3" :key="bar" class="eq-bar" :style="{ animationDelay: `${bar * -0.25}s` }" />
            </span>
          </Transition>
        </span>
      </Transition>
    </template>

    <HeartButton :track="track" class="text-gris-clair" />
    
    <!-- <button
      type="button"
      class="rounded-full p-3"
      :class="isCurrent ? 'bg-white text-gris-fonce' : 'bg-gris-fonce text-white'"
      :aria-label="isCurrent && storemusic.isPlaying ? 'Pause' : `Écouter ${track.titre}`"
      @click.stop="storemusic.togglePlayButton(track, queue, source)"
    >
      <Transition name="icon-pop" mode="out-in">
        <PauseIcon v-if="isCurrent && storemusic.isPlaying" class="w-5 h-5 fill-current" />
        <PlayIcon v-else class="w-5 h-5 fill-current" />
      </Transition>
    </button> -->
    <TrackActions :track="track" />
  </MusiqueLigne>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Play as PlayIcon, Pause as PauseIcon } from 'lucide-vue-next'
import HeartButton from './HeartButton.vue'
import MusiqueLigne from './MusiqueLigne.vue'
import TrackActions from './TrackActions.vue'
import { musicState } from '../stores/musics'
import type { Musique } from '@/types'

const storemusic = musicState()

const props = defineProps<{
  track: Musique
  // Liste dont fait partie la musique : la lecture enchaîne sur ses voisines, et seulement elles
  queue?: Musique[]
  source?: string
  compact?: boolean
}>()

// Est-ce la musique chargée dans le lecteur ?
const isCurrent = computed(() => storemusic.currentTrack?.id === props.track.id)
</script>

<style scoped>
.eq-bar {
  width: 4px;
  height: 18px;
  border-radius: 2px;
  background: #fff;
  transform-origin: bottom;
  animation: eq 0.9s ease-in-out infinite alternate;
}
@keyframes eq {
  from { transform: scaleY(0.25); }
  to { transform: scaleY(1); }
}
@media (prefers-reduced-motion: reduce) {
  .eq-bar { animation: none; transform: scaleY(0.6); }
}
</style>
