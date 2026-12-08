<!-- src/views/Profile.vue -->
<template>
  <div class="flex flex-col flex-justify-content-space-between min-h-[calc(105dvh-5rem)] md:mb-5 p-8 relative ">

    <!-- En-tête du profil -->
    <div class="flex-1 my-5">
      <div class="text-center mb-10" v-if="currentUser">
        <p class="text-sm text-gray-400">Profil</p>
        <h1 class="page-title page-title--hero">{{ displayName }}</h1>
        <p class="mt-1 font-bold" :class="currentUser.admin ? 'text-blue-500' : 'text-gray-300'">
          {{ currentUser.admin ? 'Administrateur' : 'Utilisateur.trice' }}
        </p>
        <div class="mt-3 flex justify-center gap-4 text-sm">
          <button @click="authStore.logout()" class="inline-flex items-center gap-1.5 text-gray-400 hover:text-white hover:underline">
            <LogOut class="w-4 h-4 shrink-0" aria-hidden="true" />
            Se déconnecter
          </button>
          <button @click="confirmDeleteAccount" class="inline-flex items-center gap-1.5 text-red-400 hover:text-red-300 hover:underline">
            <Trash2 class="w-4 h-4 shrink-0" aria-hidden="true" />
            Supprimer mon compte
          </button>
        </div>
      </div>
      
      <div v-if="currentUser?.admin" class="mb-8 px-4 w-max-[100px] ">
        <button 
          @click="router.push('/moderation')"
          class="w-full bg-gradient-to-br from-[#2566EB] to-[#4FA3F3] text-white font-bold py-3 rounded-xl shadow-lg flex items-center justify-center gap-2 transition-transform active:scale-95"
        >
          <ShieldCheck class="w-5 h-5" />
          Accéder à la Modération
        </button>
      </div>

      <!-- Section des Playlists -->
      <section class="">
        <div class="page-heading">
          <Disc3 class="page-heading__icon page-heading__icon--gradient" />
          <h2 class="page-title page-title--section">Playlists :</h2>
        </div>

        <!-- Grille des playlists -->
        <div class="flex gap-6 flex-columns flex-justify-content-space-evenly">
          <!-- Titres likés : toujours présente, remplie par le bouton cœur -->
          <div
            class="flex flex-col items-center gap-2 cursor-pointer w-28"
            @click="router.push(`/playlist/${LIKED_PLAYLIST_ID}`)"
          >
            <div class="w-full aspect-square rounded-xl bg-gradient-to-br from-[#2566EB] to-[#4FA3F3] flex items-center justify-center">
              <HeartIcon class="w-11 h-11 md:w-14 md:h-14 text-white" />
            </div>
            <span class="font-semibold text-sm">Titres likés</span>
            <span class="text-xs text-gray-500 -mt-2">{{ likeStore.likedTrackIds.size }} titre{{ likeStore.likedTrackIds.size > 1 ? 's' : '' }}</span>
          </div>

          <div
            v-for="playlist in playlistStore.playlists"
            :key="playlist.id"
            class="flex flex-col items-center gap-2 cursor-pointer w-28 group"
            @click="router.push(`/playlist/${playlist.id}`)"
          >
            <div class="w-full aspect-square rounded-xl overflow-hidden bg-[#282828] flex items-center justify-center transition-transform duration-200 group-hover:scale-[1.03] group-active:scale-95">
              <img v-if="playlist.cover" :src="mediaUrl(playlist.cover)" alt="" class="w-full h-full object-cover" />
              <ListMusic v-else class="w-10 h-10 text-gray-500" />
            </div>
            <span class="font-semibold text-sm text-center line-clamp-2 break-words w-full">{{ playlist.nom }}</span>
            <span class="text-xs text-gray-500 -mt-2">{{ playlist.nb_sons }} titre{{ playlist.nb_sons > 1 ? 's' : '' }}</span>
          </div>

          <!-- Nouvelle playlist (nom personnalisé) -->
          <form v-if="isCreating" class="flex flex-col gap-2 w-40" @submit.prevent="createPlaylist">
            <input
              ref="newNameInput"
              v-model="newName"
              :maxlength="PLAYLIST_NAME_MAX"
              placeholder="Nom de la playlist"
              aria-label="Nom de la nouvelle playlist"
              class="bg-[#242424] rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              @keydown.esc="isCreating = false"
            />
            <div class="flex gap-2">
              <button type="submit" :disabled="!newName.trim()" class="flex-1 rounded-lg bg-gradient-to-r from-[#2566EB] to-[#22CBEE] text-sm font-bold py-1.5 disabled:opacity-40">Créer</button>
              <button type="button" class="rounded-lg bg-[#242424] px-2 text-sm" @click="isCreating = false">Annuler</button>
            </div>
            <p v-if="createError" class="text-xs text-red-400" role="alert">{{ createError }}</p>
          </form>
          <button
            v-else
            type="button"
            class="flex flex-col items-center gap-2 w-28 group"
            @click="startCreate"
          >
            <span class="w-full aspect-square rounded-xl border-2 border-dashed border-white/15 flex items-center justify-center text-gray-500 transition-colors group-hover:border-white/40 group-hover:text-white">
              <Plus class="w-10 h-10" />
            </span>
            <span class="font-semibold text-sm text-gray-400 group-hover:text-white">Nouvelle playlist</span>
          </button>
        </div>

      </section>
    </div>
    
    <div class=" flex-1 mt-15 mb:mt-30">
      <p class="text-center text-xs text-gray-500 mb-4">
        Réalisé par <span class="font-bold text-gray-300">Alexandra</span>, avec
        <span class="font-bold bg-gradient-to-r from-[#2566EB] to-[#22CBEE] bg-clip-text text-transparent">Claude</span> ^^
      </p>
      <FooterInfo />
    </div>
    
  </div>

</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { Heart as HeartIcon, Disc3, ShieldCheck, LogOut, Trash2, ListMusic, Plus } from 'lucide-vue-next'
import FooterInfo from '../components/FooterInfo.vue'
import { computed, nextTick, onMounted, ref } from 'vue'
import { mediaUrl } from '@/utils/api'
import { PLAYLIST_NAME_MAX, usePlaylistStore } from '../stores/playlists'
import { useAuthStore } from '../stores/user'
import { musicLikeStore } from '../stores/likes'
import { LIKED_PLAYLIST_ID } from '@/utils/playlists'

const router = useRouter()
const authStore = useAuthStore()
const likeStore = musicLikeStore()

const playlistStore = usePlaylistStore()

// Le profil vient de Keycloak (via /users/current), chargé au démarrage de l'app
const currentUser = computed(() => authStore.user)

const displayName = computed(() => {
  const user = currentUser.value
  if (!user) return ''
  const fullName = [user.prenom, user.nom].filter(Boolean).join(' ')
  return fullName || user.username_minet
})

async function confirmDeleteAccount() {
  const ok = confirm(
    "Supprimer ton compte Spotif'INT ?\n\n" +
    "Tes likes, playlists et historique seront définitivement effacés. " +
    "Les sons que tu as proposés resteront en ligne, sans ton nom.\n" +
    "Ton compte MiNET n'est pas concerné."
  )
  if (!ok) return
  try {
    await authStore.deleteAccount()
  } catch (error) {
    console.error(error)
    alert("La suppression a échoué, réessaie plus tard.")
  }
}

async function fetchPlaylists() {
  try {
    await playlistStore.load()
  } catch (error) {
    console.error('Impossible de charger les playlists :', error)
  }
}

// --- Nouvelle playlist ---
const isCreating = ref(false)
const newName = ref('')
const createError = ref('')
const newNameInput = ref<HTMLInputElement | null>(null)

async function startCreate() {
  newName.value = ''
  createError.value = ''
  isCreating.value = true
  await nextTick()
  newNameInput.value?.focus()
}

async function createPlaylist() {
  try {
    await playlistStore.create(newName.value.trim())
    isCreating.value = false
  } catch (error) {
    createError.value = (error as Error).message
  }
}

onMounted(() => {
  fetchPlaylists()
})
</script>