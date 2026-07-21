<template>
  <div v-if="searchQuery" class="absolute top-full left-0 w-full mt-2 bg-[#1a1a1a] rounded-lg shadow-2xl z-50 max-h-96 overflow-y-auto">
    <!-- Chargement -->
    <div v-if="isLoading" class="px-4 py-4 text-center text-gray-400 text-sm">
      Recherche en cours...
    </div>

    <!-- Résultats trouvés -->
    <div v-else-if="results.length > 0">
      <button
        v-for="track in results"
        :key="track.id"
        @click="selectTrack(track)"
        class="w-full px-4 py-3 text-left hover:bg-[#242424] transition-colors border-b border-gray-800 last:border-b-0"
      >
        <p class="text-sm font-bold text-white">{{ track.titre }}</p>
        <p class="text-xs text-gray-400 mt-1">{{ orgNames[track.organisation_id] || 'Chargement...' }}</p>
      </button>
    </div>

    <!-- Aucun résultat -->
    <div v-else class="px-4 py-4 text-center text-gray-500 text-sm">
      Aucun titre trouvé
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import type { Musique } from '@/types'
import { apihost } from '@/utils/api'

const props = defineProps<{
  searchQuery: string
}>()

const emit = defineEmits<{
  select: [track: Musique]
}>()

const results = ref<Musique[]>([])
const orgNames = ref<Record<number, string>>({})
const isLoading = ref(false)
const router = useRouter()
let searchTimeout: number | null = null

// Rechercher les titres en fonction de la requête
watch(
  () => props.searchQuery,
  (query) => {
    // Nettoyer le timeout précédent
    if (searchTimeout) {
      clearTimeout(searchTimeout)
    }

    if (!query.trim() || query.length < 2) {
      results.value = []
      return
    }

    // Attendre 300ms avant de faire la recherche
    searchTimeout = window.setTimeout(async () => {
      isLoading.value = true
      try {
        const response = await fetch(`${apihost}/sons/recherche?q=${encodeURIComponent(query)}`)
        if (response.ok) {
          results.value = await response.json()
          
          // Charger les noms des organisations pour les résultats
          for (const track of results.value) {
            if (!orgNames.value[track.organisation_id]) {
              try {
                const orgResponse = await fetch(`${apihost}/organisations/${track.organisation_id}`)
                if (orgResponse.ok) {
                  const data = await orgResponse.json()
                  orgNames.value[track.organisation_id] = data.nom
                }
              } catch (error) {
                console.error('Erreur:', error)
              }
            }
          }
        }
      } catch (error) {
        console.error('Erreur lors de la recherche:', error)
      } finally {
        isLoading.value = false
      }
    }, 300)
  }
)

function selectTrack(track: Musique) {
  emit('select', track)
  // Naviguer vers la catégorie du son
  router.push(`/categorie/${track.organisation_id}`)
}
</script>
