<!-- Résultats de recherche (menu sous la barre) : mêmes lignes de musique que l'accueil -->
<template>
  <div v-if="searchQuery.trim()" class="absolute top-full left-0 w-full mt-2 bg-surface rounded-[1.5rem] shadow-2xl z-50 max-h-[60vh] overflow-y-auto p-3">
    <Skeletons v-if="isLoading" variant="musique" :count="3" />
    <p v-else-if="searchQuery.trim().length < 2" class="txt-s text-gris-clair text-center py-3">Tape au moins 2 lettres</p>
    <div v-else-if="results.length > 0" class="flex flex-col gap-3">
      <MusiqueBar
        v-for="track in results"
        :key="track.id"
        :track="track"
        :queue="results"
        source="Recherche"
        compact
      />
    </div>
    <EmptyState v-else :icon="SearchIcon" title="Aucune musique trouvée" />
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { Search as SearchIcon } from 'lucide-vue-next'
import type { Musique } from '@/types'
import { apihost } from '@/utils/api'
import MusiqueBar from './MusiqueBar.vue'
import Skeletons from './ui/Skeletons.vue'
import EmptyState from './ui/EmptyState.vue'

const props = defineProps<{ searchQuery: string }>()
defineEmits<{ select: [track: Musique] }>()

const results = ref<Musique[]>([])
const isLoading = ref(false)
let searchTimeout: number | undefined
let lastQuery = ''

// Recherche 300 ms après la dernière frappe
watch(
  () => props.searchQuery,
  (query) => {
    window.clearTimeout(searchTimeout)
    const q = query.trim()
    if (q.length < 2) {
      results.value = []
      isLoading.value = false
      return
    }
    isLoading.value = true
    searchTimeout = window.setTimeout(async () => {
      lastQuery = q
      try {
        const response = await fetch(`${apihost}/sons/recherche?q=${encodeURIComponent(q)}`)
        const data = response.ok ? await response.json() : []
        if (lastQuery === q) results.value = data // une réponse plus ancienne n'écrase pas la dernière
      } catch (error) {
        console.error('Erreur lors de la recherche :', error)
      } finally {
        if (lastQuery === q) isLoading.value = false
      }
    }, 300)
  },
)
</script>
