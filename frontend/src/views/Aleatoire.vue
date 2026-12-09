<!-- src/views/Aleatoire.vue -->
<template>
  <div class="p-8 md:p-12">
    <div class="page-heading">
      <Shuffle class="page-heading__icon page-heading__icon--gradient" />
      <h1 class="page-title page-title--section">Lecture aléatoire&nbsp;:</h1>
    </div>

    <div class="flex flex-col gap-4">
      <button type="button" class="btn-secondary w-full py-4" :disabled="isShuffling" @click="fetchRandomTracks">
        <Shuffle class="w-6 h-6 stroke-[url(#spotifint-gradient)] transition-transform duration-500 ease-out" :class="isShuffling ? 'rotate-180' : ''" />
        {{ isShuffling ? 'Mélange...' : 'Mélanger les musiques' }}
      </button>
      

      <Skeletons v-if="loading" variant="musique" :count="8" />
      <EmptyState v-else-if="randomTracks.length === 0" :icon="Shuffle" title="Aucune musique pour le moment" />
      <TransitionGroup v-else name="shuffle" tag="div" class="relative flex flex-col gap-4">
        <MusiqueBar
          v-for="(track, index) in randomTracks"
          :key="track.id"
          :track="track"
          :queue="randomTracks"
          :source="SOURCE"
          :style="{ '--delay': `${Math.min(index, 12) * 25}ms` }"
        />
      </TransitionGroup>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, onMounted } from 'vue'
import { Shuffle, ListMusic } from 'lucide-vue-next'
import Skeletons from '../components/ui/Skeletons.vue'
import EmptyState from '../components/ui/EmptyState.vue'
import MusiqueBar from '../components/MusiqueBar.vue'
import type { Musique } from '../types'
import { apihost } from '@/utils/api'
import { musicState } from '@/stores/musics'

const SOURCE = 'Aléatoire'
const musicStore = musicState()

const randomTracks = ref<Musique[]>([])
const isShuffling = ref(false)
const loading = ref(true)
const isPlayingHere = computed(() => musicStore.queueSource === SOURCE && Boolean(musicStore.currentTrack))

async function fetchRandomTracks() {
  if (isShuffling.value) return
  isShuffling.value = true
  try {
    const response = await fetch(`${apihost}/sons/aleatoire`)
    if (!response.ok) throw new Error('Erreur réseau')
    const data: Musique[] = await response.json()
    // Un son aléatoire joue déjà : il reste en tête, la suite suit le nouveau mélange
    const current = isPlayingHere.value ? musicStore.currentTrack : undefined
    randomTracks.value = current ? [current, ...data.filter((t) => t.id !== current.id)] : data
    musicStore.refreshQueue(randomTracks.value, SOURCE)
  } catch (error) {
    console.error('Impossible de charger les musiques :', error)
  } finally {
    // Laisse le temps à l'animation de mélange de se jouer
    loading.value = false
    setTimeout(() => (isShuffling.value = false), 450)
  }
}

onMounted(() => {
  // Retour sur la page pendant une lecture aléatoire : on réaffiche la file en cours
  if (isPlayingHere.value) {
    randomTracks.value = [...musicStore.queue]
    loading.value = false
  } else {
    fetchRandomTracks()
  }
})
</script>

<style scoped>
/* Mélange : chaque son glisse vers sa nouvelle place (FLIP), avec un léger décalage */
.shuffle-move {
  transition: transform 0.55s cubic-bezier(0.22, 1, 0.36, 1);
  transition-delay: var(--delay, 0ms);
}
.shuffle-enter-active {
  transition: opacity 0.35s ease, transform 0.45s cubic-bezier(0.22, 1, 0.36, 1);
  transition-delay: var(--delay, 0ms);
}
.shuffle-leave-active {
  transition: opacity 0.2s ease;
  position: absolute;
  width: 100%;
}
.shuffle-enter-from {
  opacity: 0;
  transform: translateY(12px);
}
.shuffle-leave-to {
  opacity: 0;
}

@media (prefers-reduced-motion: reduce) {
  .shuffle-move,
  .shuffle-enter-active,
  .shuffle-leave-active {
    transition: none;
  }
}
</style>
