<template>
  <div class="p-8 pb-32 lg:pb-12 min-h-screen">
    
    <!-- ÉTAT DE CHARGEMENT -->
    <div v-if="loading" class="flex items-center justify-center h-64 text-white/20 animate-pulse">
      <MusicIcon class="w-12 h-12" />
    </div>

    <!-- CONTENU PRINCIPAL -->
    <div v-else class="flex flex-col lg:grid lg:grid-cols-[2fr_1fr] gap-12 lg:gap-20">
      
      <!-- PARTIE GAUCHE : LISTE DES SONS -->
      <div class="flex flex-col">
        
        <!-- Header avec Retour -->
        <header class="flex items-center justify-between lg:justify-start gap-6 mb-8">
          <button @click="router.back()" class="p-2 -ml-2 hover:bg-white/5 rounded-full transition-colors group">
            <ArrowLeftIcon class="w-8 h-8 stroke-white group-hover:-translate-x-1 transition-transform" />
          </button>
          <div class="flex flex-col min-w-0">
            <!-- Fil d'Ariane : BDE et Listes › Irkall -->
            <nav v-if="parents.length" aria-label="Organisations parentes" class="flex flex-wrap items-center gap-1 text-sm text-gray-400 mb-1">
              <template v-for="parent in parents" :key="parent.id">
                <router-link :to="`/categorie/${parent.id}`" class="hover:text-white hover:underline">{{ parent.nom }}</router-link>
                <ChevronRightIcon class="w-3.5 h-3.5 opacity-60" aria-hidden="true" />
              </template>
            </nav>
            <div class="flex flex-wrap items-center gap-3">
              <h1 class="page-title page-title--hero">
                {{ organisation?.nom }}
              </h1>
              <OrganisationTags v-if="organisation && organisation.parent_id !== null" :organisation="organisation" />
            </div>
            <span class="text-xs font-bold uppercase tracking-widest opacity-40 mt-1">
              {{ tracks.length }} titres existants
            </span>
          </div>
        </header>

        <!-- Sous-organisations : clubs, mandats, listes (la gagnante d'abord) -->
        <nav v-if="subOrganisations.length" aria-label="Sous-organisations" class="flex flex-wrap gap-2 mb-8">
          <router-link
            v-for="child in subOrganisations"
            :key="child.id"
            :to="`/categorie/${child.id}`"
            class="inline-flex items-center gap-2 rounded-full bg-[#242424] hover:bg-[#333] pl-1.5 pr-3 py-1.5 text-sm font-bold transition-colors"
          >
            <img :src="child.logo || organisation?.logo || '/logos/inconnu.svg'" alt="" class="w-6 h-6 rounded-full object-contain bg-black/30" />
            {{ child.nom }}
            <OrganisationTags :organisation="child" />
          </router-link>
        </nav>

        <!-- Barre de recherche locale -->
        <div class="w-full lg:w-[450px] mb-8">
            <SearchBar 
              v-model="searchQuery"
              :placeholder="'Chercher dans ' + organisation?.nom" 
            />
        </div>

        <!-- Liste des Musiques -->
        <div class="flex flex-col gap-2">
          <Musique 
            v-for="track in filteredTracks" 
            :key="track.id" 
            :track="track" 
          />

          <!-- Message si aucun résultat de recherche -->
          <div v-if="filteredTracks.length === 0" class="mt-20 text-center opacity-20">
            <MusicIcon class="w-16 h-16 mx-auto mb-4" />
            <p class="italic tracking-widest uppercase text-sm font-bold">
              {{ searchQuery ? 'Aucun résultat pour cette recherche' : 'Aucun titre disponible' }}
            </p>
          </div>
        </div>
      </div>

      <!-- PARTIE DROITE : GROS LOGO STICKY -->
      <div class="hidden lg:flex flex-col items-center justify-center sticky top-24 h-[calc(100vh-200px)]">
        
        <div 
          class="relative w-full max-w-[320px] aspect-square flex flex-col items-center justify-center group"
        >
          <!-- Halo de couleur dynamique derrière le logo -->
          <div 
            class="absolute inset-0 rounded-full blur-[100px] opacity-20 transition-all duration-1000 group-hover:opacity-40"
            :style="{ backgroundColor: organisation?.color || '#23CBEE' }"
          ></div>

          <img 
            :src="organisation?.logo || parents.at(-1)?.logo || '/logos/inconnu.svg'" 
            class="relative z-10 w-full h-full object-contain transition-all duration-700 ease-out group-hover:scale-110 drop-shadow-2xl"
          />
        </div>

      </div>

    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft as ArrowLeftIcon, ChevronRight as ChevronRightIcon, Music as MusicIcon } from 'lucide-vue-next'
import OrganisationTags from '../components/OrganisationTags.vue'
import { ancestors, childrenOf, indexById, loadOrganisations } from '@/utils/organisations'
import SearchBar from '../components/SearchBar.vue'
import Musique from '../components/MusiqueBar.vue' // Utilise ton composant Musique standard
import type { Musique as MusiqueType, Organisation } from '@/types'
import {apihost} from '@/utils/api'
import { musicState } from '@/stores/musics'

const router = useRouter()
const musicStore = musicState()
const route = useRoute()

const organisation = ref<Organisation | null>(null)
const tracks = ref<MusiqueType[]>([])
const loading = ref(true)
const searchQuery = ref("")
const allOrganisations = ref<Organisation[]>([])

// Arbre complet (organisations publiques) pour le fil d'Ariane et les sous-organisations
loadOrganisations()
  .then((orgs) => (allOrganisations.value = orgs))
  .catch((error) => console.error("Impossible de charger l'arbre des organisations :", error))

const parents = computed(() =>
  organisation.value ? ancestors(organisation.value, indexById(allOrganisations.value)) : [],
)
const subOrganisations = computed(() =>
  organisation.value ? childrenOf(organisation.value.id, allOrganisations.value) : [],
)

// Chargement des données depuis l'API
async function loadData() {
  loading.value = true
  const orgId = route.params.id
  
  try {
    // 1. Récupère les infos de l'organisation (pour le nom, logo, couleur)
    const orgRes = await fetch(`${apihost}/organisations/${orgId}`)
    organisation.value = await orgRes.json()

    // 2. Récupère les sons via l'endpoint qui filtre déjà Parent + Mandats/Listes
    const sonsRes = await fetch(`${apihost}/sons/organisation/${orgId}`)
    tracks.value = await sonsRes.json()
    musicStore.setQueue(tracks.value)
    console.log("Sons chargés pour l'organisation :", tracks.value)
  } catch (error) {
    console.error("Erreur de chargement CategorieDetail:", error)
  } finally {
    loading.value = false
  }
}

// Recherche locale parmi les titres chargés
const filteredTracks = computed(() => {
  if (!searchQuery.value) return tracks.value
  const query = searchQuery.value.toLowerCase().trim()
  return tracks.value.filter(t => t.titre.toLowerCase().includes(query))
})

// Recharger si on change d'organisation sans quitter la page
watch(() => route.params.id, (newId) => {
  if (newId) loadData()
})

onMounted(loadData)
</script>