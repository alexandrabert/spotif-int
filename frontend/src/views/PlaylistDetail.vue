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
              :placeholder="'Chercher dans ' + playlistName"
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
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft as ArrowLeftIcon, Music as MusicIcon } from 'lucide-vue-next'
import SearchBar from '../components/SearchBar.vue'
import Musique from '../components/MusiqueBar.vue'
import { apiFetch } from '@/utils/api'
import type { Musique as MusiqueType } from '@/types'
import { musicState } from '@/stores/musics'
import { musicLikeStore } from '@/stores/likes'
import { LIKED_PLAYLIST_ID } from '@/utils/playlists'

const router = useRouter()
const route = useRoute()
const musicStore = musicState()

const likeStore = musicLikeStore()

const searchQuery = ref('')
const playlistName = ref('Playlist')
const tracks = ref<MusiqueType[]>([])

const isLikedPlaylist = computed(() => route.params.id === LIKED_PLAYLIST_ID)

async function loadLikedTracks() {
  playlistName.value = 'Titres likés'
  try {
    const res = await apiFetch('/users/me/likes')
    if (!res.ok) throw new Error(`Erreur ${res.status}`)
    tracks.value = await res.json()
    musicStore.setQueue(tracks.value)
  } catch (error) {
    console.error('Impossible de charger les titres likés :', error)
  }
}

async function loadPlaylist() {
  tracks.value = []
  if (isLikedPlaylist.value) return loadLikedTracks()

  const playlistId = Number(route.params.id)
  if (!Number.isInteger(playlistId)) return

  try {
    // Nom de la playlist (parmi celles de l'utilisateur connecté)
    const listResponse = await apiFetch('/playlists/list')
    if (listResponse.ok) {
      const playlists: Array<{ id: number; nom: string }> = await listResponse.json()
      playlistName.value = playlists.find((p) => p.id === playlistId)?.nom ?? 'Playlist'
    }

    // Sons de la playlist (le backend vérifie qu'elle appartient bien à l'utilisateur)
    const tracksResponse = await apiFetch(`/playlists/${playlistId}/sons`)
    if (!tracksResponse.ok) throw new Error(`Erreur ${tracksResponse.status}`)
    tracks.value = await tracksResponse.json()
    musicStore.setQueue(tracks.value)
  } catch (error) {
    console.error('Impossible de charger la playlist :', error)
  }
}

onMounted(loadPlaylist)
watch(() => route.params.id, loadPlaylist)

const filteredTracks = computed(() => {
  const search = searchQuery.value.trim().toLowerCase()
  // Un son déliké disparaît tout de suite des « Titres likés »
  const visible = isLikedPlaylist.value ? tracks.value.filter((t) => likeStore.isLiked(t.id)) : tracks.value
  if (!search) return visible
  return visible.filter((track) => track.titre.toLowerCase().includes(search))
})
</script>
