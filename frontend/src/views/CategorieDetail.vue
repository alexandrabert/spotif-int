<template>
  <div class="p-8 pb-32 lg:pb-12">
    
    <!-- GRILLE SPLIT VIEW -->
    <div class="flex flex-col lg:grid lg:grid-cols-[2fr_1fr] gap-12 lg:gap-20">
      
      <!-- PARTIE GAUCHE : LISTE DES SONS -->
      <div class="flex flex-col">
        
        <!-- Header avec Retour -->
        <header class="flex items-center justify-between lg:justify-start gap-6 mb-3">
          <button @click="router.back()" class="p-2 -ml-2 hover:bg-white/5 rounded-full transition-colors">
            <!-- Icone avec surcharge nomenclature et gradient -->
            <ArrowLeftIcon class="w-8 h-8  stroke-white" />
          </button>
          
          
        </header>

        <!-- Recherche spécifique -->
        <div class="w-full lg:w-[400px]">
            <SearchBar 
              :placeholder="'Chercher dans ' + route.params.name" 
              class = "mb-6"
            />
        </div>
        <!-- Liste des Musiques -->
        <div class="flex flex-col gap-4">
          <Musique 
            v-for="track in filteredTracks" 
            :key="track.id" 
            :track="track" 
          />

          <!-- Message si vide -->
          <div v-if="filteredTracks.length === 0" class="mt-20 text-center opacity-20">
            <MusicIcon class="w-16 h-16 mx-auto mb-4" />
            <p class="italic tracking-widest uppercase text-sm font-bold">Aucun titre disponible</p>
          </div>
        </div>
      </div>

      <!-- PARTIE DROITE : GROS LOGO (Desktop uniquement - Maquette 7) -->
      <div class="hidden lg:flex flex-col items-center justify-center sticky top-12 h-[calc(100vh-150px)]">
        
        <div class="relative w-full max-w-[300px] aspect-square flex flex-col items-center justify-center group">
          <img 
            :src="store.getLogoByName(String(route.params.name))" 
            class="w-full h-full object-contain transition-all duration-1000 ease-in-out group-hover:scale-115 drop-shadow-[0_0_50px_rgba(35,203,238,0.1)]"
          />
          
        </div>

      </div>

    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useMusicStore } from '../stores/musicStore'
import { ArrowLeft as ArrowLeftIcon, Music as MusicIcon } from 'lucide-vue-next'
import SearchBar from '../components/SearchBar.vue'
import Musique from '../components/MusiqueBar.vue'

const store = useMusicStore()
const router = useRouter()
const route = useRoute()

const filteredTracks = computed(() => {
  const urlName = String(route.params.name).toLowerCase().trim()
  
  // 1. Trouver l'organisation correspondant à l'URL (ex: BDE)
  const currentOrg = store.organisations.find(o => o.nom.toLowerCase().trim() === urlName)
  if (!currentOrg) return []

  // 2. Créer le tableau des IDs autorisés pour l'affichage
  // On commence par ajouter l'organisation elle-même
  let allowedOrgIds = [currentOrg.id]

  // 3. LOGIQUE SPÉCIALE : 
  // On cherche les organisations enfants qui sont des 'liste' ou 'mandat'
  const children = store.organisations.filter(o => 
    o.parent_id === currentOrg.id && (o.type === 'liste' || o.type === 'mandat')
  )
  
  // On ajoute leurs IDs à notre liste d'IDs autorisés
  const childrenIds = children.map(c => c.id)
  allowedOrgIds = [...allowedOrgIds, ...childrenIds]

  // 4. Filtrage final de mockTracks
  return store.mockTracks.filter(track => 
    allowedOrgIds.includes(Number(track.auteur))
  )
})
</script>