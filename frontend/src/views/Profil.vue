<!-- src/views/Profil.vue -->
<template>
  <div class="p-8 md:p-12 flex flex-col min-h-full">
    <div class="flex-1">
      <!-- En-tête du profil -->
      <header v-if="currentUser" class="text-center my-5 mb-10">
        <p class="txt-s text-gris-clair">Profil</p>
        <h1 class="page-title page-title--section">{{ authStore.displayName }}</h1>
        <p class="mt-1 txt-s font-bold" :class="currentUser.admin ? 'text-bleu-clair' : 'text-gris-clair'">
          {{ currentUser.admin ? 'Administrateur' : 'Utilisateur.trice' }}
        </p>
        <div class="mt-3 flex justify-center gap-4 txt-s">
          <button class="inline-flex items-center gap-1.5 text-gris-clair" @click="authStore.logout()">
            <LogOut class="w-4 h-4 shrink-0" aria-hidden="true" /> Se déconnecter
          </button>
          <button class="inline-flex items-center gap-1.5 text-rouge" @click="confirmDeleteAccount">
            <Trash2 class="w-4 h-4 shrink-0" aria-hidden="true" /> Supprimer mon compte
          </button>
        </div>
      </header>

      <!-- Modération : ouvre un calque par-dessus le profil -->
      <button v-if="currentUser?.admin" type="button" class="btn-primary w-full py-3 mb-10 txt-m" @click="router.push('/profil/moderation')">
        <ShieldCheck class="w-5 h-5" />
        Modération
        <span v-if="notificationCount" class="ml-1 inline-flex items-center gap-1 rounded-xl bg-white/25 px-2 py-0.5 txt-xs" :aria-label="`${notificationCount} notification(s)`">
          <Bell class="w-3.5 h-3.5" /> {{ notificationCount }}
        </span>
      </button>

      <!-- Playlists -->
      <section>
        <div class="page-heading">
          <Disc3 class="page-heading__icon page-heading__icon--gradient" />
          <h2 class="page-title page-title--subsection">Playlists&nbsp;:</h2>
        </div>

        <div class="grid grid-cols-3 gap-4 md:gap-6 md:max-w-xl">
          <!-- Musiques likées : toujours présente, remplie par le bouton cœur -->
          <PlaylistCard
            title="Musiques likées"
            :count="likeStore.likedTrackIds.size"
            :icon="HeartIcon"
            highlight
            @click="router.push(`/playlist/${LIKED_PLAYLIST_ID}`)"
          />
          <Skeletons v-if="loadingPlaylists" variant="carte" :count="2" with-label grid-class="contents" />
          <template v-else>
            <PlaylistCard
              v-for="playlist in playlistStore.playlists"
              :key="playlist.id"
              :title="playlist.nom"
              :count="playlist.nb_sons"
              :covers="playlist.covers"
              @click="router.push(`/playlist/${playlist.id}`)"
            />
          </template>

          <!-- Nouvelle playlist (nom personnalisé) -->
          <form v-if="isCreating" class="col-span-3 flex flex-col gap-2" @submit.prevent="createPlaylist">
            <input
              ref="newNameInput"
              v-model="newName"
              :maxlength="PLAYLIST_NAME_MAX"
              placeholder="Nom de la playlist"
              aria-label="Nom de la nouvelle playlist"
              class="field txt-s px-3 py-2"
              @keydown.esc="isCreating = false"
            />
            <div class="flex gap-2">
              <button type="submit" :disabled="!newName.trim()" class="btn-primary flex-1 py-1.5">Créer</button>
              <button type="button" class="btn-secondary px-2 py-1.5" @click="isCreating = false">Annuler</button>
            </div>
            <p v-if="createError" class="txt-xs text-rouge" role="alert">{{ createError }}</p>
          </form>
          <button v-else type="button" class="flex flex-col items-center gap-2 w-full min-w-0" @click="startCreate">
            <span class="w-full aspect-square rounded-xl border-2 border-dashed border-gris flex items-center justify-center text-gris-clair">
              <Plus class="w-1/3 h-1/3" />
            </span>
            <span class="font-bold txt-s text-gris-clair">Nouvelle playlist</span>
          </button>
        </div>
      </section>
    </div>

    <footer class="mt-16">
      <FooterInfo />
    </footer>

    <!-- Calque de modération (/profil/moderation) -->
    <router-view v-slot="{ Component }">
      <Transition name="layer">
        <LayerSheet v-if="Component" title="Modération" :icon="ShieldCheck" @close="router.push('/profil')">
          <component :is="Component" />
        </LayerSheet>
      </Transition>
    </router-view>
  </div>
</template>

<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router'
import { Bell, Heart as HeartIcon, Disc3, ShieldCheck, LogOut, Trash2, Plus } from 'lucide-vue-next'
import FooterInfo from '../components/FooterInfo.vue'
import PlaylistCard from '../components/PlaylistCard.vue'
import LayerSheet from '../components/ui/LayerSheet.vue'
import Skeletons from '../components/ui/Skeletons.vue'
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { apiFetch } from '@/utils/api'
import { confirmDialog, errorDialog } from '@/utils/dialog'
import { PLAYLIST_NAME_MAX, usePlaylistStore } from '../stores/playlists'
import { useAuthStore } from '../stores/user'
import { musicLikeStore } from '../stores/likes'
import { LIKED_PLAYLIST_ID } from '@/utils/playlists'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const likeStore = musicLikeStore()
const playlistStore = usePlaylistStore()
const loadingPlaylists = ref(true)

// Le profil vient de Keycloak (via /users/current), chargé au démarrage de l'app
const currentUser = computed(() => authStore.user)

// Pastille sur le bouton « Modération » : notifications à traiter
const notificationCount = ref(0)
async function fetchNotificationCount() {
  if (!authStore.isAdmin) return
  try {
    const res = await apiFetch('/notifications')
    notificationCount.value = res.ok ? (await res.json()).length : 0
  } catch {
    notificationCount.value = 0
  }
}
// Mise à jour en fermant le calque de modération
watch(() => route.name, (name) => name === 'profil' && fetchNotificationCount())

async function confirmDeleteAccount() {
  const ok = await confirmDialog({
    title: "Supprimer ton compte Spotif'INT ?",
    message:
      'Tes likes, playlists et historique seront définitivement effacés. ' +
      'Les musiques que tu as proposées resteront en ligne, sans ton nom.\n' +
      "Ton compte MiNET n'est pas concerné.",
    confirmLabel: 'Supprimer mon compte',
    danger: true,
  })
  if (!ok) return
  try {
    await authStore.deleteAccount()
  } catch (error) {
    console.error(error)
    errorDialog('La suppression a échoué, réessaie plus tard.')
  }
}

async function fetchPlaylists() {
  try {
    await playlistStore.load()
  } catch (error) {
    console.error('Impossible de charger les playlists :', error)
  } finally {
    loadingPlaylists.value = false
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
  fetchNotificationCount()
})
</script>

<style>
/* Calque de modération : monte depuis le bas */
.layer-enter-active,
.layer-leave-active {
  transition: opacity 0.35s;
}
.layer-enter-from,
.layer-leave-to {
  opacity: 0.999; /* durée de la transition (l'effet visible est sur le panneau) */
}
.layer-enter-active .layer-panel {
  transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1);
}
.layer-leave-active .layer-panel {
  transition: transform 0.25s ease-in;
}
.layer-enter-from .layer-panel,
.layer-leave-to .layer-panel {
  transform: translateY(100%);
}
.layer-enter-active .layer-backdrop,
.layer-leave-active .layer-backdrop {
  transition: opacity 0.3s ease;
}
.layer-enter-from .layer-backdrop,
.layer-leave-to .layer-backdrop {
  opacity: 0 !important;
}
@media (prefers-reduced-motion: reduce) {
  .layer-enter-active .layer-panel,
  .layer-leave-active .layer-panel {
    transition: none;
  }
}
</style>
