<template>
  <div class="p-8 md:p-12">
    <!-- En-tête avec retour (comme les catégories) -->
    <header class="flex items-center gap-4 my-5">
      <BackButton fallback="/profil" />
      <div class="flex flex-col min-w-0 flex-1">
        <!-- Renommage sur place -->
        <form v-if="isRenaming" class="flex flex-wrap items-center gap-2" @submit.prevent="saveName">
          <input
            ref="renameInput"
            v-model="draftName"
            :maxlength="PLAYLIST_NAME_MAX"
            aria-label="Nouveau nom de la playlist"
            class="field flex-1 min-w-0 font-bold"
            @keydown.esc="isRenaming = false"
          />
          <button type="submit" class="btn-icon bg-bleu" aria-label="Enregistrer le nom"><CheckIcon class="w-5 h-5" /></button>
          <button type="button" class="btn-icon" aria-label="Annuler" @click="isRenaming = false"><XIcon class="w-5 h-5" /></button>
        </form>
        <div v-else-if="loading" class="flex flex-col gap-2">
          <div class="skeleton h-8 w-2/3" />
          <div class="skeleton h-3 w-1/4" />
        </div>
        <template v-else>
          <h1 class="page-title page-title--section truncate">{{ playlistName }}</h1>
          <span class="txt-xs font-bold uppercase tracking-widest text-gris-clair mt-1">
            {{ filteredTracks.length }} musique{{ filteredTracks.length > 1 ? 's' : '' }}
          </span>
        </template>
      </div>
      <!-- Playlist personnelle : renommer / supprimer -->
      <div v-if="!isLikedPlaylist && !isRenaming && !loading" class="flex items-center gap-1 shrink-0">
        <button class="p-2 rounded-xl text-gris-clair" aria-label="Renommer la playlist" @click="startRename">
          <PencilIcon class="w-5 h-5" />
        </button>
        <button class="p-2 rounded-xl text-rouge" aria-label="Supprimer la playlist" @click="deletePlaylist">
          <Trash2Icon class="w-5 h-5" />
        </button>
      </div>
    </header>

    <SearchBar v-model="searchQuery" :placeholder="'Chercher dans ' + playlistName" class="mb-6" />

    <Skeletons v-if="loading" variant="musique" :count="5" />
    <EmptyState v-else-if="filteredTracks.length === 0" :title="searchQuery ? 'Aucun résultat pour cette recherche' : 'Aucune musique dans cette playlist'">
      <template v-if="!isLikedPlaylist && !searchQuery">
        Pour ajouter une musique, touche <EllipsisVerticalIcon class="inline w-4 h-4" /> à côté du bouton lecture.
      </template>
    </EmptyState>
    <div v-else class="flex flex-col gap-4">
      <Musique
        v-for="track in filteredTracks"
        :key="track.id"
        :track="track"
        :queue="filteredTracks"
        :source="playlistName"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Check as CheckIcon, EllipsisVertical as EllipsisVerticalIcon, Pencil as PencilIcon, Trash2 as Trash2Icon, X as XIcon } from 'lucide-vue-next'
import BackButton from '../components/ui/BackButton.vue'
import EmptyState from '../components/ui/EmptyState.vue'
import Skeletons from '../components/ui/Skeletons.vue'
import { confirmDialog } from '@/utils/dialog'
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
const loading = ref(true)

const isLikedPlaylist = computed(() => route.params.id === LIKED_PLAYLIST_ID)

async function loadLikedTracks() {
  playlistName.value = 'Musiques likées'
  try {
    const res = await apiFetch('/users/me/likes')
    if (!res.ok) throw new Error(`Erreur ${res.status}`)
    tracks.value = await res.json()
  } catch (error) {
    console.error('Impossible de charger les musiques likées :', error)
  }
}

async function loadPlaylist() {
  tracks.value = []
  loading.value = true
  try {
    await (isLikedPlaylist.value ? loadLikedTracks() : loadPersonalPlaylist())
  } finally {
    loading.value = false
  }
}

async function loadPersonalPlaylist() {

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
  const ok = await confirmDialog({
    title: `Supprimer la playlist « ${playlistName.value} » ?`,
    message: 'Les musiques restent sur le site.',
    confirmLabel: 'Supprimer',
    danger: true,
  })
  if (!ok) return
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
  // Une musique délikée disparaît tout de suite des « Musiques likées »
  const visible = isLikedPlaylist.value ? tracks.value.filter((t) => likeStore.isLiked(t.id)) : tracks.value
  if (!search) return visible
  return visible.filter((track) => track.titre.toLowerCase().includes(search))
})
</script>
