<!--
  Bouton « ... » d'un son : ajout à une playlist (existante ou nouvelle, nom personnalisé).
  Mobile : panneau qui monte du bas ; ordinateur : fenêtre centrée.
-->
<template>
  <button
    type="button"
    :class="buttonClass"
    :aria-label="label"
    aria-haspopup="dialog"
    @click.stop="open"
  >
    <component :is="icon" :class="iconClass" />
  </button>

  <Teleport to="body">
    <Transition name="sheet-fade">
      <div v-if="isOpen" class="fixed inset-0 z-[200] bg-black/60 backdrop-blur-sm" @click="close" />
    </Transition>
    <Transition name="sheet">
      <div
        v-if="isOpen"
        role="dialog"
        aria-modal="true"
        :aria-label="`Options pour ${track.titre}`"
        class="sheet fixed z-[201] inset-x-0 bottom-0 md:inset-auto md:left-1/2 md:top-1/2 md:w-[420px] bg-[#1e1e1e] text-white rounded-t-3xl md:rounded-3xl shadow-2xl max-h-[85dvh] flex flex-col pb-[env(safe-area-inset-bottom)]"
      >
        <!-- Poignée (mobile) -->
        <div class="md:hidden mx-auto mt-3 h-1.5 w-10 rounded-full bg-white/20" aria-hidden="true" />

        <!-- Son concerné -->
        <header class="flex items-center gap-3 px-5 pt-4 pb-3 border-b border-white/5">
          <img :src="mediaUrl(track.cover) || '/logos/inconnu.svg'" alt="" class="w-12 h-12 rounded-lg object-cover bg-black/30" />
          <div class="min-w-0 flex-1">
            <p class="font-bold truncate">{{ track.titre }}</p>
            <p class="text-xs text-gray-400">Ajouter à une playlist</p>
          </div>
          <button type="button" class="p-2 -mr-2 text-gray-400 hover:text-white" aria-label="Fermer" @click="close">
            <X class="w-5 h-5" />
          </button>
        </header>

        <!-- Pas connecté -->
        <div v-if="!auth.isAuthenticated" class="p-6 flex flex-col items-center gap-4 text-center">
          <ListPlus class="w-10 h-10 text-gray-500" />
          <p class="text-sm text-gray-300">Connecte-toi pour créer tes playlists.</p>
          <button type="button" class="btn-gradient" @click="auth.login(currentPath)">Se connecter</button>
        </div>

        <div v-else class="flex flex-col min-h-0">
          <!-- Nouvelle playlist -->
          <form class="px-5 py-3 flex gap-2" @submit.prevent="createAndAdd">
            <input
              ref="nameInput"
              v-model="newName"
              :maxlength="PLAYLIST_NAME_MAX"
              placeholder="Nouvelle playlist : choisis un nom"
              aria-label="Nom de la nouvelle playlist"
              class="flex-1 min-w-0 bg-[#2a2a2a] rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 placeholder:text-gray-500"
            />
            <button type="submit" class="btn-gradient shrink-0" :disabled="!newName.trim() || busy !== null">
              <Plus class="w-4 h-4" /> Créer
            </button>
          </form>
          <p v-if="error" class="px-5 pb-2 text-sm text-red-400" role="alert">{{ error }}</p>

          <!-- Playlists existantes -->
          <ul class="overflow-y-auto px-2 pb-4 md:pb-3">
            <li v-if="loading" class="px-3 py-4 text-sm text-gray-500">Chargement…</li>
            <li v-else-if="store.playlists.length === 0" class="px-3 py-4 text-sm text-gray-500">
              Tu n'as pas encore de playlist : crée la première ci-dessus.
            </li>
            <li v-for="playlist in store.playlists" :key="playlist.id">
              <button
                type="button"
                class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl hover:bg-white/5 transition-colors text-left disabled:opacity-60"
                :aria-pressed="Boolean(playlist.contient)"
                :disabled="busy === playlist.id"
                @click="toggle(playlist.id)"
              >
                <div class="w-11 h-11 rounded-lg bg-[#2a2a2a] overflow-hidden shrink-0 flex items-center justify-center">
                  <img v-if="playlist.cover" :src="mediaUrl(playlist.cover)" alt="" class="w-full h-full object-cover" />
                  <Music v-else class="w-5 h-5 text-gray-500" />
                </div>
                <div class="min-w-0 flex-1">
                  <p class="font-semibold text-sm truncate">{{ playlist.nom }}</p>
                  <p class="text-xs text-gray-500">{{ playlist.nb_sons }} titre{{ playlist.nb_sons > 1 ? 's' : '' }}</p>
                </div>
                <span
                  class="w-7 h-7 rounded-full flex items-center justify-center transition-all duration-200"
                  :class="playlist.contient ? 'bg-gradient-to-r from-[#2566EB] to-[#22CBEE] scale-100' : 'border border-white/30 scale-90'"
                >
                  <Check v-if="playlist.contient" class="w-4 h-4" />
                  <Plus v-else class="w-4 h-4 text-gray-400" />
                </span>
              </button>
            </li>
          </ul>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
import { nextTick, onBeforeUnmount, ref, watch, type Component } from 'vue'
import { Check, ListPlus, MoreHorizontal, Music, Plus, X } from 'lucide-vue-next'
import type { Musique } from '@/types'
import { mediaUrl } from '@/utils/api'
import { useAuthStore } from '@/stores/user'
import { PLAYLIST_NAME_MAX, usePlaylistStore } from '@/stores/playlists'

const props = withDefaults(
  defineProps<{ track: Musique; buttonClass?: string; iconClass?: string; icon?: Component; label?: string }>(),
  {
    buttonClass: 'p-2 text-gray-400 hover:text-white transition-colors',
    iconClass: 'w-6 h-6',
    icon: () => MoreHorizontal,
    label: "Plus d'options pour ce son",
  },
)

const auth = useAuthStore()
const store = usePlaylistStore()

const isOpen = ref(false)
const loading = ref(false)
const busy = ref<number | 'new' | null>(null)
const error = ref('')
const newName = ref('')
const nameInput = ref<HTMLInputElement | null>(null)
const currentPath = window.location.pathname

async function open() {
  isOpen.value = true
  error.value = ''
  newName.value = ''
  if (!auth.isAuthenticated) return
  loading.value = true
  try {
    await store.load(props.track.id)
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    loading.value = false
  }
  await nextTick()
  // Sur ordinateur on peut taper directement ; sur mobile on évite d'ouvrir le clavier d'office
  if (window.matchMedia('(min-width: 768px)').matches) nameInput.value?.focus()
}

function close() {
  isOpen.value = false
}

// Échap ferme le panneau, où que soit le focus
const onKeydown = (event: KeyboardEvent) => event.key === 'Escape' && close()
watch(isOpen, (value) =>
  value ? document.addEventListener('keydown', onKeydown) : document.removeEventListener('keydown', onKeydown),
)
onBeforeUnmount(() => document.removeEventListener('keydown', onKeydown))

async function run(key: number | 'new', action: () => Promise<unknown>) {
  if (busy.value !== null) return
  busy.value = key
  error.value = ''
  try {
    await action()
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    busy.value = null
  }
}

// Ajout fait : la fenêtre se ferme ; un retrait la laisse ouverte (on peut en décocher plusieurs)
const toggle = (playlistId: number) =>
  run(playlistId, async () => {
    const adding = !store.playlists.find((p) => p.id === playlistId)?.contient
    await store.toggleSong(playlistId, props.track.id)
    if (adding) close()
  })

const createAndAdd = () =>
  run('new', async () => {
    const playlist = await store.create(newName.value.trim())
    await store.addSong(playlist.id, props.track.id)
    newName.value = ''
    close()
  })
</script>
