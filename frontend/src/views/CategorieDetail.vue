<template>
  <div class="p-8 md:p-12">
    <div class="flex flex-col lg:grid lg:grid-cols-[2fr_1fr] gap-12 lg:gap-20">
      <!-- PARTIE GAUCHE : LISTE DES MUSIQUES -->
      <div class="flex flex-col">
        <!-- En-tête avec retour -->
        <header class="flex items-center gap-4 my-5">
          <BackButton fallback="/categories" />
          <div v-if="loading" class="flex-1 flex flex-col gap-2">
            <div class="skeleton h-8 w-2/3" />
            <div class="skeleton h-3 w-1/4" />
          </div>
          <div v-else class="flex flex-col min-w-0">
            <!-- Fil d'Ariane : BDE › Irkall -->
            <nav v-if="parents.length" aria-label="Organisations parentes" class="flex flex-wrap items-center gap-1 txt-s text-gris-clair mb-1">
              <template v-for="parent in parents" :key="parent.id">
                <router-link :to="`/categorie/${parent.id}`" class="hover:underline">{{ parent.nom }}</router-link>
                <ChevronRightIcon class="w-3.5 h-3.5 opacity-60" aria-hidden="true" />
              </template>
            </nav>
            <h1 class="page-title page-title--section truncate">{{ organisation?.nom }}</h1>
            <span class="txt-xs font-bold uppercase tracking-widest text-gris-clair mt-1">
              {{ tracks.length }} musique{{ tracks.length > 1 ? 's' : '' }}
            </span>
          </div>
        </header>

        <!-- Recherche dans la catégorie -->
        <div class="w-full lg:w-[450px] mb-8">
          <SearchBar v-model="searchQuery" :placeholder="'Chercher dans ' + (organisation?.nom ?? '')" />
        </div>

        <Skeletons v-if="loading" variant="musique" :count="6" />
        <EmptyState
          v-else-if="filteredTracks.length === 0"
          :title="searchQuery ? 'Aucun résultat pour cette recherche' : 'Aucune musique pour le moment'"
        />
        <div v-else class="flex flex-col gap-4">
          <Musique
            v-for="track in filteredTracks"
            :key="track.id"
            :track="track"
            :queue="filteredTracks"
            :source="organisation?.nom"
          />
        </div>
      </div>

      <!-- PARTIE DROITE : GROS LOGO (ordinateur) -->
      <div class="hidden lg:flex flex-col items-center justify-center sticky top-24 h-[calc(100vh-200px)]">
        <div v-if="loading" class="skeleton w-full max-w-[320px] aspect-square" />
        <div v-else class="relative w-full max-w-[320px] aspect-square flex flex-col items-center justify-center">
          <div
            class="absolute inset-0 rounded-full blur-[100px] opacity-20"
            :style="{ backgroundColor: organisation?.color || 'var(--color-bleu-clair)' }"
          ></div>
          <OrgLogo
            :src="organisation?.logo || parents.at(-1)?.logo"
            :alt="organisation?.nom"
            class="relative z-10 w-full h-full object-contain drop-shadow-2xl"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ChevronRight as ChevronRightIcon } from 'lucide-vue-next'
import BackButton from '../components/ui/BackButton.vue'
import EmptyState from '../components/ui/EmptyState.vue'
import OrgLogo from '../components/ui/OrgLogo.vue'
import Skeletons from '../components/ui/Skeletons.vue'
import { ancestors, indexById, loadOrganisations } from '@/utils/organisations'
import SearchBar from '../components/SearchBar.vue'
import Musique from '../components/MusiqueBar.vue' // Utilise ton composant Musique standard
import type { Musique as MusiqueType, Organisation } from '@/types'
import {apihost} from '@/utils/api'

const route = useRoute()

const organisation = ref<Organisation | null>(null)
const tracks = ref<MusiqueType[]>([])
const loading = ref(true)
const searchQuery = ref("")
const allOrganisations = ref<Organisation[]>([])

// Arbre complet (organisations publiques) pour le fil d'Ariane
loadOrganisations()
  .then((orgs) => (allOrganisations.value = orgs))
  .catch((error) => console.error("Impossible de charger l'arbre des organisations :", error))

const parents = computed(() =>
  organisation.value ? ancestors(organisation.value, indexById(allOrganisations.value)) : [],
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