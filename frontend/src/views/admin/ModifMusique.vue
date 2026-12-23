<template>
  <div class="p-8 md:p-12">
    <header class="flex items-center gap-4 my-5">
      <BackButton fallback="/moderation" />
      <div v-if="!track" class="skeleton h-8 w-2/3" />
      <h1 v-else class="page-title page-title--section truncate">Modifier : {{ track.titre }}</h1>
    </header>

    <Skeletons v-if="!track" variant="ligne" :count="4" />

    <div v-else class="flex flex-col gap-6 max-w-3xl">
      <button type="button" class="btn-primary w-full py-4 txt-m" @click="saveChanges">
        <SaveIcon class="w-5 h-5" /> Enregistrer
      </button>

      <!-- 1. Statut (les vedettes sont automatiques : la dernière musique publiée) -->
      <section class="bg-surface p-5 rounded-xl flex flex-col gap-4">
        <h2 class="page-title page-title--subsection">Publication&nbsp;:</h2>
        <label class="flex flex-col gap-2">
          <span class="txt-s font-bold text-gris-clair">Statut</span>
          <select v-model="editData.status" class="field">
            <option value="en_attente">En attente</option>
            <option value="validee">Validée (en ligne)</option>
            <option value="refusee">Refusée</option>
            <option value="masquee">Masquée</option>
          </select>
        </label>
      </section>

      <!-- 2. Informations -->
      <section class="bg-surface p-5 rounded-xl flex flex-col gap-4">
        <h2 class="page-title page-title--subsection">Informations&nbsp;:</h2>
        <label class="flex flex-col gap-2">
          <span class="txt-s font-bold text-gris-clair">Titre</span>
          <input v-model="editData.titre" class="field" />
        </label>
        <div class="flex flex-col gap-2">
          <span class="txt-s font-bold text-gris-clair">Organisation</span>
          <OrganisationField
            v-model="editData.organisation_id"
            :organisations="organisations"
            placeholder="Association ou club : tape pour chercher"
            input-class="field"
            select-class="field"
          />
        </div>
      </section>

      <!-- 3. Fichiers -->
      <section class="bg-surface p-5 rounded-xl flex flex-col gap-6">
        <h2 class="page-title page-title--subsection">Fichiers&nbsp;:</h2>

        <div class="flex flex-col gap-2">
          <span class="txt-s font-bold text-gris-clair">Fichier audio (.mp3)</span>
          <div class="flex gap-2">
            <input v-model="editData.fichier" class="field flex-1 font-mono" aria-label="Chemin du fichier audio" />
            <button type="button" class="btn-icon px-3" aria-label="Envoyer un fichier audio" @click="triggerAudio">
              <UploadIcon class="w-4 h-4" />
            </button>
          </div>
          <input type="file" ref="audioInput" @change="onAudioChange" accept="audio/*,.mp4,.mkv,.mov,.webm" class="hidden" />
          <p v-if="newAudioFile" class="txt-xs text-bleu-clair font-bold">Nouveau fichier : {{ newAudioFile.name }}</p>
        </div>

        <div class="flex flex-col gap-2">
          <span class="txt-s font-bold text-gris-clair">Pochette (.png / .jpg / .webp)</span>
          <div class="flex items-center gap-4">
            <img
              v-if="coverPreview"
              :src="coverPreview"
              alt="Pochette"
              class="w-20 h-20 rounded-xl object-cover bg-gris-fonce shrink-0"
              :class="removeCover ? 'opacity-30 grayscale' : ''"
            />
            <div class="flex flex-col gap-2 txt-xs">
              <span v-if="newCoverFile" class="text-bleu-clair font-bold">Nouvelle image : {{ newCoverFile.name }}</span>
              <span v-else-if="removeCover" class="text-rouge font-bold">Pochette retirée : le logo de l'organisation sera affiché</span>
              <span v-else-if="!hasUploadedCover" class="text-gris-clair">Pas de pochette : logo de l'organisation</span>
              <div class="flex gap-2">
                <button type="button" class="btn-secondary" @click="triggerCover">
                  <ImageIcon class="w-4 h-4" /> {{ hasUploadedCover || newCoverFile ? 'Remplacer' : 'Ajouter' }}
                </button>
                <button v-if="(hasUploadedCover && !removeCover) || newCoverFile" type="button" class="btn-ghost text-rouge" @click="clearCover">
                  <Trash2Icon class="w-4 h-4" /> Retirer
                </button>
              </div>
            </div>
          </div>
          <input type="file" ref="coverInput" @change="onCoverChange" accept=".png,.jpg,.jpeg,.webp" class="hidden" />
        </div>

        <div class="flex flex-col gap-2">
          <span class="txt-s font-bold text-gris-clair">Lien YouTube / SoundCloud</span>
          <div class="flex gap-2">
            <input v-model="editData.lien_ext" class="field flex-1 font-mono" placeholder="https://www.youtube.com/..." aria-label="Lien externe" />
            <a
              v-if="editData.lien_ext && editData.lien_ext.startsWith('http')"
              :href="editData.lien_ext"
              target="_blank"
              rel="noopener noreferrer"
              class="btn-icon px-3"
              title="Ouvrir le lien dans un nouvel onglet"
            >
              <ExternalLinkIcon class="w-4 h-4 text-bleu-clair" />
            </a>
          </div>
        </div>
      </section>

      <!-- 4. Statistiques -->
      <section class="bg-surface p-5 rounded-xl flex flex-col gap-4">
        <h2 class="page-title page-title--subsection">Statistiques&nbsp;:</h2>
        <div class="grid grid-cols-2 gap-4">
          <label class="flex flex-col gap-2">
            <span class="txt-s font-bold text-gris-clair">Likes</span>
            <input type="number" v-model="editData.liked_musiques" class="field" />
          </label>
          <label class="flex flex-col gap-2">
            <span class="txt-s font-bold text-gris-clair">Vues</span>
            <input type="number" v-model="editData.vues" class="field" />
          </label>
        </div>
      </section>

      <!-- 5. Zone dangereuse -->
      <section class="bg-rouge/10 p-5 rounded-xl border border-rouge/30 flex flex-col sm:flex-row sm:items-center gap-4">
        <div class="flex-1">
          <h2 class="page-title page-title--subsection text-rouge">Supprimer la musique&nbsp;:</h2>
          <p class="txt-s text-gris-clair mt-1">
            Définitif : la musique, son fichier audio et sa pochette sont effacés, et elle disparaît des likes et playlists.
            Pour la retirer temporairement, choisis plutôt le statut « Masquée ».
          </p>
        </div>
        <button type="button" class="btn-danger" :disabled="isDeleting" @click="deleteTrack">
          <Trash2Icon class="w-4 h-4" />
          {{ isDeleting ? 'Suppression…' : 'Supprimer' }}
        </button>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { apiErrorMessage } from '@/stores/playlists'
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Save as SaveIcon, Upload as UploadIcon, Image as ImageIcon, ExternalLink as ExternalLinkIcon, Trash2 as Trash2Icon } from 'lucide-vue-next'
import { apiFetch, mediaUrl } from '@/utils/api'
import type { Organisation } from '@/types'
import OrganisationField from '@/components/OrganisationField.vue'
import BackButton from '@/components/ui/BackButton.vue'
import Skeletons from '@/components/ui/Skeletons.vue'
import { confirmDialog, errorDialog } from '@/utils/dialog'

interface TrackFormData {
  titre: string
  organisation_id: number | null
  fichier: string
  lien_ext: string
  status: string
  liked_musiques: number
  vues: number
}

interface TrackApiData {
  id: number
  titre: string
  organisation_id?: number | string | null
  audio_url?: string
  fichier?: string
  lien_ext?: string | null
  cover?: string | null
  status?: string
  liked?: number
  liked_musiques?: number
  vues?: number
  [key: string]: any
}

const route = useRoute()
const router = useRouter()

const track = ref<TrackApiData | null>(null)
const editData = ref<TrackFormData>({
  titre: '',
  organisation_id: null,
  fichier: '',
  lien_ext: '',
  status: 'en_attente',
  liked_musiques: 0,
  vues: 0
})
const organisations = ref<Organisation[]>([])

// Refs pour les fichiers locaux
const audioInput = ref<HTMLInputElement | null>(null)
const coverInput = ref<HTMLInputElement | null>(null)
const newAudioFile = ref<File | null>(null)
const newCoverFile = ref<File | null>(null)

const allTracks = ref<TrackApiData[]>([])

function normalizeTrackData(trackData: TrackApiData): TrackFormData {
  return {
    titre: trackData.titre ?? '',
    organisation_id: trackData.organisation_id == null ? null : Number(trackData.organisation_id),
    fichier: trackData.audio_url ?? trackData.fichier ?? '',
    lien_ext: trackData.lien_ext ?? '',
    status: trackData.status ?? 'en_attente',
    liked_musiques: trackData.liked ?? trackData.liked_musiques ?? 0,
    vues: trackData.vues ?? 0
  }
}

async function fetchOrganisations() {
  try {
    // Toutes les organisations, masquées comprises : un admin peut y déplacer un son
    const response = await apiFetch(`/organisations/all-org`)
    if (!response.ok) throw new Error('Erreur réseau')
    const data = await response.json()
    organisations.value = Array.isArray(data) ? data : []
  } catch (error) {
    console.error('Impossible de charger les organisations :', error)
  }
}

async function fetchAllTracks() {
  try {
    const response = await apiFetch(`/sons/admin/all`)
    if (!response.ok) throw new Error('Erreur réseau')

    const data = await response.json()
    allTracks.value = Array.isArray(data) ? data : []
  } catch (error) {
    console.error('Impossible de charger les musiques :', error)
  }
}

onMounted(async () => {
  await fetchOrganisations()
  await fetchAllTracks()

  const trackId = Number(route.params.id)
  const foundTrack = allTracks.value.find((t) => Number(t.id) === trackId)

  if (foundTrack) {
    track.value = foundTrack
    editData.value = normalizeTrackData(foundTrack)
  } else {
    router.push('/moderation')
  }
})

// Déclencheurs de sélection de fichier
const triggerAudio = () => audioInput.value?.click()
const triggerCover = () => coverInput.value?.click()

const onAudioChange = (e: Event) => {
  const file = (e.target as HTMLInputElement).files?.[0]
  if (file) {
    newAudioFile.value = file
    editData.value.fichier = file.name
  }
}

const onCoverChange = (e: Event) => {
  const file = (e.target as HTMLInputElement).files?.[0]
  if (file) {
    newCoverFile.value = file
    removeCover.value = false
  }
}

// Pochette envoyée (pas le logo de l'organisation affiché par défaut)
const hasUploadedCover = computed(() => Boolean(track.value?.cover?.startsWith('media/uploads/covers/')))
const removeCover = ref(false)
const newCoverUrl = ref('')
watch(newCoverFile, (file) => {
  if (newCoverUrl.value) URL.revokeObjectURL(newCoverUrl.value)
  newCoverUrl.value = file ? URL.createObjectURL(file) : ''
})
onBeforeUnmount(() => newCoverUrl.value && URL.revokeObjectURL(newCoverUrl.value))
const coverPreview = computed(() => newCoverUrl.value || mediaUrl(track.value?.cover) || '')

function clearCover() {
  if (newCoverFile.value) {
    newCoverFile.value = null
    if (coverInput.value) coverInput.value.value = ''
  } else {
    removeCover.value = true
  }
}

const isDeleting = ref(false)

async function deleteTrack() {
  if (!track.value) return
  const ok = await confirmDialog({
    title: `Supprimer définitivement « ${track.value.titre} » ?`,
    message: 'La musique, son fichier audio et sa pochette seront effacés.',
    confirmLabel: 'Supprimer',
    danger: true,
  })
  if (!ok) return
  isDeleting.value = true
  try {
    const res = await apiFetch(`/sons/${track.value.id}`, { method: 'DELETE' })
    if (!res.ok && res.status !== 404) throw new Error(`Erreur ${res.status}`)
    // Retour là d'où l'on vient (modération ou catalogue), à l'endroit quitté
    if (window.history.state?.back) router.back()
    else router.push('/moderation')
  } catch (error) {
    console.error(error)
    errorDialog('La suppression a échoué, réessaie plus tard.')
  } finally {
    isDeleting.value = false
  }
}

async function saveChanges() {
  if (!track.value) return

  try {
    const formData = new FormData()
    formData.append('titre', editData.value.titre)
    if (editData.value.organisation_id !== null) formData.append('organisation_id', String(editData.value.organisation_id))
    formData.append('lien_ext', editData.value.lien_ext || '')
    formData.append('status', editData.value.status)
    formData.append('liked', String(editData.value.liked_musiques))
    formData.append('vues', String(editData.value.vues))

    if (newAudioFile.value) {
      formData.append('audio_file', newAudioFile.value)
    }
    if (newCoverFile.value) {
      formData.append('cover_file', newCoverFile.value)
    } else if (removeCover.value) {
      formData.append('remove_cover', 'true')
    }

    const response = await apiFetch(`/sons/${track.value.id}`, {
      method: 'PATCH',
      body: formData
    })

    if (!response.ok) {
      const errorText = await response.text()
      throw new Error(errorText || 'Échec de la sauvegarde')
    }

    const savedTrack = await response.json()
    track.value = savedTrack
    editData.value = normalizeTrackData(savedTrack)
    router.back()
  } catch (error) {
    console.error('Erreur lors de la sauvegarde :', error)
    errorDialog("L'enregistrement a échoué, réessaie plus tard.")
  }
}
</script>