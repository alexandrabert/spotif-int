<template>
  <div class="p-8 md:p-12">
    <HomeHeader />
    <SearchBar v-model="searchQuery" placeholder="Chercher une musique..." class="mb-5">
      <template #results>
        <SearchResults :searchQuery="searchQuery" @select="searchQuery = ''" />
      </template>
    </SearchBar>

    <div class="flex flex-col lg:grid lg:grid-cols-[2fr_1fr] gap-10 lg:gap-16">
      <!-- Derniers ajouts -->
      <section class="order-2 lg:order-1">
        <div class="page-heading">
          <PlayIcon class="page-heading__icon page-heading__icon--gradient" />
          <h2 class="page-title page-title--section">Dernier ajout&nbsp;:</h2>
        </div>
        <Skeletons v-if="loadingRecent" variant="musique" :count="7" />
        <EmptyState v-else-if="recentTracks.length === 0" title="Aucune musique pour le moment" />
        <div v-else class="flex flex-col gap-4">
          <MusiqueBar
            v-for="track in recentTracks"
            :key="track.id"
            :track="track"
            :queue="recentTracks"
            source="Derniers ajouts"
          />
        </div>
      </section>

      <!-- En vedette : côte à côte sur mobile, l'une sous l'autre sur ordinateur -->
      <section class="order-1 lg:order-2 flex flex-col items-center lg:items-start">
        <div class="page-heading w-full">
          <StarIcon class="page-heading__icon page-heading__icon--gradient" />
          <h2 class="page-title page-title--section">En vedette&nbsp;:</h2>
        </div>
        <Skeletons
          v-if="loadingVedettes"
          variant="vedette"
          :count="2"
          grid-class="flex flex-row lg:flex-col gap-3 lg:gap-6 w-full justify-center lg:justify-start"
        />
        <EmptyState v-else-if="vedettes.length === 0" :icon="StarIcon" title="Aucune musique en vedette" />
        <div v-else class="flex flex-row lg:flex-col gap-3 lg:gap-6 w-full justify-center lg:justify-start">
          <VedetteCard v-for="v in vedettes" :key="v.id" :track="v" :queue="vedetteQueue(v)" />
        </div>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Star as StarIcon, Play as PlayIcon } from 'lucide-vue-next'
import HomeHeader from '../components/HomeHeader.vue'
import MusiqueBar from '../components/MusiqueBar.vue'
import SearchBar from '../components/SearchBar.vue'
import SearchResults from '../components/SearchResults.vue'
import VedetteCard from '../components/VedetteCard.vue'
import Skeletons from '../components/ui/Skeletons.vue'
import EmptyState from '../components/ui/EmptyState.vue'
import type { Musique } from '@/types'
import { apihost } from '@/utils/api'

const searchQuery = ref('')
const recentTracks = ref<Musique[]>([])
const vedettes = ref<Musique[]>([])
const loadingRecent = ref(true)
const loadingVedettes = ref(true)

// Lancée depuis une vedette : cette vedette, l'autre, puis les derniers ajouts
function vedetteQueue(start: Musique): Musique[] {
  const ids = new Set(vedettes.value.map((track) => track.id))
  return [start, ...vedettes.value.filter((track) => track.id !== start.id), ...recentTracks.value.filter((track) => !ids.has(track.id))]
}

async function fetchList(path: string): Promise<Musique[]> {
  const response = await fetch(`${apihost}${path}`)
  if (!response.ok) throw new Error(`Erreur ${response.status}`)
  return response.json()
}

onMounted(() => {
  fetchList('/sons/recent?limit=7')
    .then((data) => (recentTracks.value = data))
    .catch((error) => console.error('Impossible de charger les musiques :', error))
    .finally(() => (loadingRecent.value = false))
  fetchList('/sons/vedettes')
    .then((data) => (vedettes.value = data))
    .catch((error) => console.error('Impossible de charger les vedettes :', error))
    .finally(() => (loadingVedettes.value = false))
})
</script>
