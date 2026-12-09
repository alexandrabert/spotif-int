<!-- Bouton « drapeau » : signaler un son à la modération -->
<template>
  <button
    v-if="trigger" type="button" :class="buttonClass" aria-label="Signaler la musique" aria-haspopup="dialog" @click.stop="open">
    <Flag :class="iconClass" />
  </button>

  <BottomSheet :open="isOpen" :label="`Signaler ${track.titre}`" @close="close">
        <header class="flex items-center gap-3 px-5 pt-4 pb-3 border-b border-white/5">
          <div class="w-10 h-10 rounded-xl bg-rouge/15 flex items-center justify-center shrink-0">
            <Flag class="w-5 h-5 text-rouge" />
          </div>
          <div class="min-w-0 flex-1">
            <p class="font-bold truncate">Signaler « {{ track.titre }} »</p>
            <p class="txt-xs text-gris-clair">La modération sera prévenue, sans ton nom.</p>
          </div>
          <button type="button" class="p-2 -mr-2 text-gris-clair " aria-label="Fermer" @click="close">
            <X class="w-5 h-5" />
          </button>
        </header>

        <div v-if="!auth.isAuthenticated" class="p-6 flex flex-col items-center gap-4 text-center">
          <p class="txt-s text-white">Connecte-toi pour signaler une musique.</p>
          <button type="button" class="btn-gradient" @click="auth.login(currentPath)">Se connecter</button>
        </div>

        <!-- Merci -->
        <div v-else-if="sent" class="p-8 flex flex-col items-center gap-3 text-center">
          <CircleCheck class="w-10 h-10 text-white" />
          <p class="font-bold">Merci, c'est transmis.</p>
          <p class="txt-s text-gris-clair">La modération va écouter cette musique.</p>
        </div>

        <form v-else class="flex flex-col gap-2 p-5 overflow-y-auto" @submit.prevent="send">
          <fieldset class="flex flex-col gap-1.5">
            <legend class="txt-xs font-bold uppercase tracking-wider text-gris-clair mb-2">Motif</legend>
            <label
              v-for="(libelle, code) in MOTIFS"
              :key="code"
              class="flex items-center gap-3 rounded-xl px-3 py-2.5 cursor-pointer transition-colors"
              :class="motif === code ? 'bg-white/10' : ''"
            >
              <input v-model="motif" type="radio" name="motif" :value="code" class="accent-bleu-clair w-4 h-4" />
              <span class="txt-s">{{ libelle }}</span>
            </label>
          </fieldset>
          <textarea
            v-model="commentaire"
            maxlength="300"
            rows="2"
            placeholder="Précisions (facultatif)"
            aria-label="Précisions"
            class="mt-2 bg-gris-fonce rounded-xl px-4 py-3 txt-s resize-none focus:outline-none focus:ring-2 focus:ring-bleu placeholder:text-gris-clair"
          />
          <p v-if="error" class="txt-s text-rouge" role="alert">{{ error }}</p>
          <button type="submit" class="btn-gradient justify-center mt-2" :disabled="!motif || sending">
            {{ sending ? 'Envoi…' : 'Envoyer le signalement' }}
          </button>
        </form>
  </BottomSheet>
</template>

<script setup lang="ts">
import BottomSheet from '@/components/ui/BottomSheet.vue'
import { onBeforeUnmount, ref, watch } from 'vue'
import { CircleCheck, Flag, X } from 'lucide-vue-next'
import type { Musique } from '@/types'
import { apiFetch } from '@/utils/api'
import { useAuthStore } from '@/stores/user'
import { apiErrorMessage } from '@/stores/playlists'

const props = withDefaults(defineProps<{ track: Musique; buttonClass?: string; iconClass?: string; trigger?: boolean }>(), {
  trigger: true,
  buttonClass: 'p-2 text-gris-clair transition-colors',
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

defineExpose({ open })
</script>
