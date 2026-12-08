<!-- Bouton « drapeau » : signaler un son à la modération -->
<template>
  <button type="button" :class="buttonClass" aria-label="Signaler ce son" aria-haspopup="dialog" @click.stop="open">
    <Flag :class="iconClass" />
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
        :aria-label="`Signaler ${track.titre}`"
        class="sheet fixed z-[201] inset-x-0 bottom-0 md:inset-auto md:left-1/2 md:top-1/2 md:w-[420px] bg-[#1e1e1e] text-white rounded-t-3xl md:rounded-3xl shadow-2xl max-h-[85dvh] flex flex-col pb-[env(safe-area-inset-bottom)]"
      >
        <div class="md:hidden mx-auto mt-3 h-1.5 w-10 rounded-full bg-white/20" aria-hidden="true" />
        <header class="flex items-center gap-3 px-5 pt-4 pb-3 border-b border-white/5">
          <div class="w-10 h-10 rounded-lg bg-red-500/15 flex items-center justify-center shrink-0">
            <Flag class="w-5 h-5 text-red-400" />
          </div>
          <div class="min-w-0 flex-1">
            <p class="font-bold truncate">Signaler « {{ track.titre }} »</p>
            <p class="text-xs text-gray-400">La modération sera prévenue, sans ton nom.</p>
          </div>
          <button type="button" class="p-2 -mr-2 text-gray-400 hover:text-white" aria-label="Fermer" @click="close">
            <X class="w-5 h-5" />
          </button>
        </header>

        <div v-if="!auth.isAuthenticated" class="p-6 flex flex-col items-center gap-4 text-center">
          <p class="text-sm text-gray-300">Connecte-toi pour signaler un son.</p>
          <button type="button" class="btn-gradient" @click="auth.login(currentPath)">Se connecter</button>
        </div>

        <!-- Merci -->
        <div v-else-if="sent" class="p-8 flex flex-col items-center gap-3 text-center">
          <CircleCheck class="w-10 h-10 text-green-400" />
          <p class="font-bold">Merci, c'est transmis.</p>
          <p class="text-sm text-gray-400">La modération va écouter ce son.</p>
        </div>

        <form v-else class="flex flex-col gap-2 p-5 overflow-y-auto" @submit.prevent="send">
          <fieldset class="flex flex-col gap-1.5">
            <legend class="text-xs font-bold uppercase tracking-wider text-gray-500 mb-2">Motif</legend>
            <label
              v-for="(libelle, code) in MOTIFS"
              :key="code"
              class="flex items-center gap-3 rounded-xl px-3 py-2.5 cursor-pointer transition-colors"
              :class="motif === code ? 'bg-white/10' : 'hover:bg-white/5'"
            >
              <input v-model="motif" type="radio" name="motif" :value="code" class="accent-[#22CBEE] w-4 h-4" />
              <span class="text-sm">{{ libelle }}</span>
            </label>
          </fieldset>
          <textarea
            v-model="commentaire"
            maxlength="300"
            rows="2"
            placeholder="Précisions (facultatif)"
            aria-label="Précisions"
            class="mt-2 bg-[#2a2a2a] rounded-xl px-4 py-3 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 placeholder:text-gray-500"
          />
          <p v-if="error" class="text-sm text-red-400" role="alert">{{ error }}</p>
          <button type="submit" class="btn-gradient justify-center mt-2" :disabled="!motif || sending">
            {{ sending ? 'Envoi…' : 'Envoyer le signalement' }}
          </button>
        </form>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
import { onBeforeUnmount, ref, watch } from 'vue'
import { CircleCheck, Flag, X } from 'lucide-vue-next'
import type { Musique } from '@/types'
import { apiFetch } from '@/utils/api'
import { useAuthStore } from '@/stores/user'
import { apiErrorMessage } from '@/stores/playlists'

const props = withDefaults(defineProps<{ track: Musique; buttonClass?: string; iconClass?: string }>(), {
  buttonClass: 'p-2 text-gray-400 hover:text-white transition-colors',
  iconClass: 'w-6 h-6',
})

// Mêmes codes que le backend (api/signalements.py)
const MOTIFS: Record<string, string> = {
  mauvaise_info: 'Mauvais titre ou mauvaise organisation',
  son: 'Problème de son (coupé, trop faible, illisible)',
  droits: "Droits d'auteur",
  autre: 'Autre',
}

const auth = useAuthStore()
const isOpen = ref(false)
const motif = ref('')
const commentaire = ref('')
const sending = ref(false)
const sent = ref(false)
const error = ref('')
const currentPath = window.location.pathname
let closeTimer: number | undefined

function open() {
  motif.value = ''
  commentaire.value = ''
  error.value = ''
  sent.value = false
  isOpen.value = true
}

function close() {
  isOpen.value = false
  window.clearTimeout(closeTimer)
}

async function send() {
  sending.value = true
  error.value = ''
  try {
    const res = await apiFetch(`/sons/${props.track.id}/signalement`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ motif: motif.value, commentaire: commentaire.value || null }),
    })
    if (!res.ok) throw new Error(await apiErrorMessage(res))
    sent.value = true
    closeTimer = window.setTimeout(close, 1800)
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    sending.value = false
  }
}

const onKeydown = (event: KeyboardEvent) => event.key === 'Escape' && close()
watch(isOpen, (value) =>
  value ? document.addEventListener('keydown', onKeydown) : document.removeEventListener('keydown', onKeydown),
)
onBeforeUnmount(() => {
  document.removeEventListener('keydown', onKeydown)
  window.clearTimeout(closeTimer)
})
</script>
