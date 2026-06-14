<template>
  <div 
    @click="store.openAndPlayTrack(track as any)"
    class="relative w-full max-w-[290px] aspect-square rounded-[1.5rem] lg:rounded-[2rem] overflow-hidden bg-[#1a1a1a] border border-gray-800 cursor-pointer group shadow-2xl transition-all active:scale-95 hover:border-gray-600"
    
    >
    <!-- Image (Cover ou Logo) -->
    <img 
      :src="track.cover || org?.logo || '/logos/default.png'"  
      class="w-full h-full transition-transform duration-500 group-hover:scale-120"
      :class="!track.cover ? 'p-8 lg:p-12 object-contain opacity-30' : 'object-cover opacity-60'"
      
    />
    
    <!-- Overlay Gradient -->
    <div class="absolute inset-0 bg-gradient-to-t from-black via-black/40 to-transparent"></div>

    <!-- Texte -->
    <div class="absolute bottom-0 left-0 w-full p-4 lg:p-8 text-center lg:text-left">
      <p class="text-sm lg:text-xl font-black text-white drop-shadow-lg uppercase tracking-tight">
        {{ track.titre }}
      </p>
      <p 
        class="font-bold text-[10px] lg:text-base uppercase tracking-widest mt-0.5"
        style="color: grey"
      >
        {{ org?.nom || 'Inconnu' }}
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useMusicStore } from '@/stores/musicStore'
import type { Musique } from '@/types'
import {apihost} from '@/utils/api'

const props = defineProps<{
  track: Musique
}>()

const org = ref() // Valeur par défaut au cas où l'API échoue

async function getOrganisation() {
  try {
    const response = await fetch(`${apihost}/organisations/${props.track.organisation_id}`)
    if (!response.ok) throw new Error('Erreur réseau')
    const data = await response.json()
    org.value = data // On met à jour la variable réactive
  } catch (error) {
    org.value = 'Inconnu'
  }
}

onMounted(() => {
  getOrganisation()
})
console.log("Données de la vedette :", props.track)

const store = useMusicStore()
</script>