<template>
  <div 
    @click="store.toggleTrackButton(track, queue, 'En vedette')"
    class="relative w-full max-w-[290px] aspect-square rounded-xl overflow-hidden bg-surface border border-gris-fonce cursor-pointer group shadow-2xl transition-all interactive"
    >
    <!-- Image (Cover ou Logo) -->
    <img 
      :src="mediaUrl(track.cover) || org?.logo || '/logos/inconnu.svg'"  
      class="w-full h-full transition-transform duration-500 "
      :class="!track.cover ? 'p-8 lg:p-12 object-contain opacity-30' : 'object-cover opacity-60'"
      
    />
    
    <!-- Overlay Gradient -->
    <div class="absolute inset-0 bg-gradient-to-t from-black via-black/40 to-transparent"></div>

    <!-- Texte -->
    <div class="absolute bottom-0 left-0 w-full p-4 lg:p-8 text-center lg:text-left">
      <!-- Même texte que les lignes de musique -->
      <p class="font-bold txt-m text-white truncate drop-shadow-lg">{{ track.titre }}</p>
      <p class="txt-s text-gris-clair truncate">Par {{ org?.nom || 'Inconnu' }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { mediaUrl } from '@/utils/api'
import { getOrganisation as fetchOrganisation } from '@/utils/organisations'
import { ref, onMounted } from 'vue'
import { musicState } from '@/stores/musics'
import type { Musique } from '@/types'

const props = defineProps<{
  track: Musique
  queue?: Musique[]
}>()

const org = ref() // Valeur par défaut au cas où l'API échoue

async function getOrganisation() {
  try {
    const data = await fetchOrganisation(props.track.organisation_id)
    org.value = data // On met à jour la variable réactive
  } catch (error) {
    org.value = 'Inconnu'
  }
}

onMounted(() => {
  getOrganisation()
})

const store = musicState()
</script>