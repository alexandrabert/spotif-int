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

          <div class="flex flex-col min-w-0 flex-1">
            <!-- Renommage sur place -->
            <form v-if="isRenaming" class="flex flex-wrap items-center gap-2" @submit.prevent="saveName">
              <input
                ref="renameInput"
                v-model="draftName"
                :maxlength="PLAYLIST_NAME_MAX"
                aria-label="Nouveau nom de la playlist"
                class="flex-1 min-w-0 bg-[#242424] rounded-xl px-4 py-2 text-xl font-bold focus:outline-none focus:ring-2 focus:ring-blue-500"
                @keydown.esc="isRenaming = false"
              />
              <button type="submit" class="p-2 rounded-lg bg-blue-600 hover:bg-blue-500" aria-label="Enregistrer le nom"><CheckIcon class="w-5 h-5" /></button>
              <button type="button" class="p-2 rounded-lg bg-[#242424] hover:bg-[#333]" aria-label="Annuler" @click="isRenaming = false"><XIcon class="w-5 h-5" /></button>
            </form>
            <h1 v-else class="page-title page-title--hero truncate">{{ playlistName }}</h1>
            <span class="text-xs font-bold uppercase tracking-widest opacity-40 mt-1">
              {{ filteredTracks.length }} titre{{ filteredTracks.length > 1 ? 's' : '' }}
            </span>
            <p v-if="actionError" class="text-sm text-red-400 mt-1" role="alert">{{ actionError }}</p>
          </div>

          <!-- Playlist personnelle : renommer / supprimer -->
          <div v-if="!isLikedPlaylist && !isRenaming" class="flex items-center gap-1 shrink-0">
            <button class="p-2 rounded-full text-gray-400 hover:text-white hover:bg-white/5" aria-label="Renommer la playlist" @click="startRename">
              <PencilIcon class="w-5 h-5" />
            </button>
            <button class="p-2 rounded-full text-gray-400 hover:text-red-400 hover:bg-red-500/10" aria-label="Supprimer la playlist" @click="deletePlaylist">
              <Trash2Icon class="w-5 h-5" />
            </button>
          </div>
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
            :queue="filteredTracks"
            :source="playlistName"
          />

          <!-- Message si vide -->
          <div v-if="filteredTracks.length === 0" class="mt-20 text-center">
            <MusicIcon class="w-16 h-16 mx-auto mb-4 opacity-20" />
            <p class="italic tracking-widest uppercase text-sm font-bold opacity-20">Aucun titre disponible</p>
            <p v-if="!isLikedPlaylist && !searchQuery" class="text-sm text-gray-500 mt-3">
              Pour ajouter un son, ouvre-le dans le lecteur et touche <MoreHorizontalIcon class="inline w-4 h-4" />.
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft as ArrowLeftIcon, Check as CheckIcon, MoreHorizontal as MoreHorizontalIcon, Music as MusicIcon, Pencil as PencilIcon, Trash2 as Trash2Icon, X as XIcon } from 'lucide-vue-next'
import { PLAYLIST_NAME_MAX, apiErrorMessage, usePlaylistStore } from '@/stores/playlists'
import SearchBar from '../components/SearchBar.vue'
import Musique from '../components/MusiqueBar.vue'
import { apiFetch } from '@/utils/api'
import type { Musique as MusiqueType } from '@/types'
import { musicLikeStore } from '@/stores/likes'
import { LIKED_PLAYLIST_ID } from '@/utils/playlists'

const router = useRouter()
const route = useRoute()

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
    // Nom de la playlist (le backend vérifie qu'elle appartient bien à l'utilisateur)
    const infoResponse = await apiFetch(`/playlists/${playlistId}`)
    if (!infoResponse.ok) throw new Error(await apiErrorMessage(infoResponse))
    playlistName.value = (await infoResponse.json()).nom

    // Sons de la playlist (le backend vérifie qu'elle appartient bien à l'utilisateur)
    const tracksResponse = await apiFetch(`/playlists/${playlistId}/sons`)
    if (!tracksResponse.ok) throw new Error(`Erreur ${tracksResponse.status}`)
    tracks.value = await tracksResponse.json()
  } catch (error) {
    console.error('Impossible de charger la playlist :', error)
  }
}

// --- Renommer / supprimer (playlists personnelles) ---
const playlistStore = usePlaylistStore()
const isRenaming = ref(false)
const draftName = ref('')
const actionError = ref('')
const renameInput = ref<HTMLInputElement | null>(null)

async function startRename() {
  draftName.value = playlistName.value
  actionError.value = ''
  isRenaming.value = true
  await nextTick()
  renameInput.value?.select()
}

async function saveName() {
  try {
    const playlist = await playlistStore.rename(Number(route.params.id), draftName.value)
    playlistName.value = playlist.nom
    isRenaming.value = false
    actionError.value = ''
  } catch (error) {
    actionError.value = (error as Error).message
  }
}

async function deletePlaylist() {
  if (!confirm(`Supprimer la playlist « ${playlistName.value} » ?\nLes sons restent sur le site.`)) return
  try {
    await playlistStore.remove(Number(route.params.id))
    router.push('/profil')
  } catch (error) {
    actionError.value = (error as Error).message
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
