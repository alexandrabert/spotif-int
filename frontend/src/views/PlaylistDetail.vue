<template>
  <div class="p-8 pb-32 lg:pb-12">
    
    <!-- GRILLE SPLIT VIEW -->
    <div class="flex flex-col lg:grid lg:grid-cols-[1fr] gap-12 lg:gap-20">
      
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
        <div class="w-full ">
            <SearchBar
              v-model="searchQuery"
              :placeholder="'Chercher dans ' + String(route.params.name)"
              class="mb-6"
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
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft as ArrowLeftIcon, Music as MusicIcon } from 'lucide-vue-next'
import SearchBar from '../components/SearchBar.vue'
import Musique from '../components/MusiqueBar.vue'
import { apihost } from '@/utils/api'
import type { Musique as MusiqueType } from '@/types'

const router = useRouter()
const route = useRoute()
const searchQuery = ref('')
const organisations = ref<Array<{ id: number; nom: string; type: string; parent_id: number | null }>>([])
const tracks = ref<MusiqueType[]>([])

async function loadPlaylistData() {
  try {
    const [orgResponse, trackResponse] = await Promise.all([
      fetch(`${apihost}/organisations`),
      fetch(`${apihost}/sons`),
    ])

    const orgPayload = await orgResponse.json()
    const trackPayload = await trackResponse.json()

    organisations.value = Array.isArray(orgPayload) ? orgPayload : (orgPayload.organisations ?? [])

    const normalizedTracks = (Array.isArray(trackPayload) ? trackPayload : (trackPayload.musiques ?? trackPayload.sons ?? [])) as Array<Record<string, any>>
    tracks.value = normalizedTracks.map((track: Record<string, any>) => ({
      id: Number(track.id ?? track.musique_id ?? 0),
      titre: String(track.titre ?? track.nom ?? 'Titre inconnu'),
      organisation_id: Number(track.organisation_id ?? track.auteur ?? track.organisation?.id ?? 0),
      audio_url: String(track.audio_url ?? track.url ?? ''),
      lien_ext: track.lien_ext ?? null,
      cover: track.cover ?? track.pochette ?? null,
      status: (track.status ?? 'validee') as MusiqueType['status'],
      uploader_id: Number(track.uploader_id ?? track.propose_par ?? 0),
      liked: Number(track.liked ?? track.likes ?? 0),
      vues: Number(track.vues ?? 0),
      date_creation: String(track.date_creation ?? new Date().toISOString()),
      date_suppression: track.date_suppression ?? null,
      organisation: track.organisation ?? null,
      uploadeur: track.uploadeur ?? null,
      playlist_links: track.playlist_links ?? [],
      liked_links: track.liked_links ?? [],
      history_links: track.history_links ?? [],
      vedette_link: track.vedette_link ?? null,
    }))
  } catch (error) {
    console.error('Impossible de charger les données de la playlist :', error)
    organisations.value = []
    tracks.value = []
  }
}

onMounted(() => {
  loadPlaylistData()
})

const filteredTracks = computed(() => {
  const urlName = String(route.params.name).toLowerCase().trim()
  const currentOrg = organisations.value.find(o => o.nom.toLowerCase().trim() === urlName)
  if (!currentOrg) return []

  let allowedOrgIds = [currentOrg.id]
  const children = organisations.value.filter(o =>
    o.parent_id === currentOrg.id && (o.type === 'liste' || o.type === 'mandat')
  )

  const childrenIds = children.map(c => c.id)
  allowedOrgIds = [...allowedOrgIds, ...childrenIds]

  return tracks.value.filter((track) => {
    const authorId = Number((track as any).auteur ?? track.organisation_id ?? track.organisation?.id ?? 0)
    const matchesOrg = allowedOrgIds.includes(authorId)
    const normalizedSearch = searchQuery.value.trim().toLowerCase()

    if (!matchesOrg) return false
    if (!normalizedSearch) return true

    return track.titre.toLowerCase().includes(normalizedSearch)
  })
})
</script>