<template>
  <div class="p-8 pb-32" v-if="track">
    <!-- Header -->
    <header class="page-heading mb-8">
      <button @click="router.back()" class="p-2 -ml-2 hover:bg-white/5 rounded-full transition-colors">
        <ArrowLeftIcon class="page-heading__icon page-heading__icon--sm text-white" />
      </button>
      <h1 class="page-title page-title--subsection">Éditer : {{ track.titre }}</h1>
    </header>

    <div class="flex flex-col gap-6">
      <!-- SAUVEGARDER -->
      <div class="left-0 w-full z-50">
        <button 
            @click="saveChanges" 
            class="w-full bg-blue-600 hover:bg-blue-500 text-white font-bold py-4 rounded-xl shadow-xl shadow-blue-600/15 transition-all flex items-center justify-center gap-2 uppercase tracking-widest text-sm"
        >
            <SaveIcon class="w-5 h-5" />
            Sauvegarder en base de données
        </button>
      </div>

      <!-- 1. ACTIONS RAPIDES -->
      <section class="grid grid-cols-1 gap-4">
        <div class="bg-[#1e1e1e] p-4 rounded-xl flex items-center justify-between border border-gray-800 shadow-m">
          <div class="flex items-center gap-3">
            <div :class="isVedette ? 'bg-yellow-500/20 p-2 rounded-lg' : 'bg-gray-800 p-2 rounded-lg'">
                <StarIcon class="w-5 h-5" :class="isVedette ? 'text-yellow-400 fill-current' : 'text-gray-500'" />
            </div>
            <span class="font-bold text-m text-white">Mettre en Vedette</span>
          </div>
          <button 
            @click="handleVedetteToggle" 
            class="text-[10px] font-bold px-4 py-1.5 rounded-full transition-all active:scale-95 shadow-inner"
            :class="isVedette ? 'bg-yellow-600 text-white' : 'bg-gray-700 text-gray-300'"
          >
            {{ isVedette ? 'OUI' : 'NON' }}
          </button>
        </div>

        <div class="bg-[#1e1e1e] p-4 rounded-xl flex flex-col gap-2 border border-gray-800">
          <label class="text-[10px] font-bold uppercase tracking-tighter text-orange-400 mb-1">Statut Modération</label>
          <select v-model="editData.status" class="w-full bg-black/40 border border-orange-500/30 rounded-lg p-3 text-m text-white focus:ring-1 focus:ring-orange-500 focus:outline-none transition-all">
            <option value="en_attente">⏳ En attente</option>
            <option value="validee">🟢 Validée</option>
            <option value="refusee">🔴 Refusée</option>
            <option value="masquee">🔘 Masquée</option>
          </select>
        </div>
      </section>

      <!-- 2. INFORMATIONS GÉNÉRALES -->
      <section class="bg-[#1e1e1e] p-5 rounded-2xl border border-gray-800 flex flex-col gap-4">
        <h2 class="text-[10px] font-bold uppercase tracking-widest text-blue-500 mb-2">Détails</h2>
        
        <div class="flex flex-col gap-1">
          <label class="text-[10px] font-bold uppercase tracking-tighter text-gray-500 mb-1">Titre</label>
          <input v-model="editData.titre" class="w-full bg-black/40 border border-gray-700 rounded-lg p-3 text-m text-white focus:ring-1 focus:ring-blue-500 focus:outline-none" />
        </div>

        <div class="flex flex-col gap-1">
          <label class="text-[10px] font-bold uppercase tracking-tighter text-gray-500 mb-1">Organisation</label>
          <OrganisationField
            v-model="editData.organisation_id"
            :organisations="organisations"
            placeholder="Association ou club : tape pour chercher"
            input-class="bg-black/40 border border-gray-700 rounded-lg p-3 text-m text-white focus:ring-1 focus:ring-blue-500 focus:outline-none"
            select-class="w-full bg-black/40 border border-gray-700 rounded-lg p-3 text-m text-white"
          />
        </div>
      </section>

      <!-- 3. MÉDIAS (AUDIO & IMAGE) -->
      <section class="bg-[#1e1e1e] p-5 rounded-2xl border border-gray-800 flex flex-col gap-6">
        <h2 class="text-[10px] font-bold uppercase tracking-widest text-purple-500 mb-2">Fichiers & Serveur</h2>
        
        <!-- AUDIO -->
        <div class="flex flex-col gap-2">
          <label class="text-[10px] font-bold uppercase tracking-tighter text-gray-500">Fichier audio (.mp3)</label>
          <div class="flex gap-2">
            <input v-model="editData.fichier" class="flex-1 bg-black/40 border border-gray-700 rounded-lg p-3 text-m font-mono text-white focus:ring-1 focus:ring-purple-500 focus:outline-none" />
            <button @click="triggerAudio" type="button" class="bg-gray-800 p-3 rounded-lg hover:bg-gray-700 transition-colors">
              <UploadIcon class="w-4 h-4 text-purple-400" />
            </button>
          </div>
          <input type="file" ref="audioInput" @change="onAudioChange" accept="audio/*" class="hidden" />
          <p v-if="newAudioFile" class="text-[10px] text-purple-400 italic font-bold">Nouveau fichier sélectionné : {{ newAudioFile.name }}</p>
        </div>

        <!-- IMAGE -->
        <div class="flex flex-col gap-2">
          <label class="text-[10px] font-bold uppercase tracking-tighter text-gray-500">Pochette (.png / .jpg / .webp)</label>
          <div class="flex items-center gap-4">
            <img
              v-if="coverPreview"
              :src="coverPreview"
              alt="Pochette"
              class="w-20 h-20 rounded-xl object-cover bg-black/40 shrink-0"
              :class="removeCover ? 'opacity-30 grayscale' : ''"
            />
            <div class="flex flex-col gap-2 text-xs">
              <span v-if="newCoverFile" class="text-purple-400 italic font-bold">Nouvelle image : {{ newCoverFile.name }}</span>
              <span v-else-if="removeCover" class="text-red-400 italic font-bold">Pochette retirée : le logo de l'organisation sera affiché</span>
              <span v-else-if="!hasUploadedCover" class="text-gray-500 italic">Pas de pochette : logo de l'organisation</span>
              <div class="flex gap-2">
                <button @click="triggerCover" type="button" class="inline-flex items-center gap-1.5 bg-gray-800 px-3 py-2 rounded-lg hover:bg-gray-700 transition-colors">
                  <ImageIcon class="w-4 h-4 text-purple-400" /> {{ hasUploadedCover || newCoverFile ? 'Remplacer' : 'Ajouter' }}
                </button>
                <button
                  v-if="(hasUploadedCover && !removeCover) || newCoverFile"
                  @click="clearCover"
                  type="button"
                  class="inline-flex items-center gap-1.5 text-red-400 px-3 py-2 rounded-lg hover:bg-red-500/10 transition-colors"
                >
                  <Trash2Icon class="w-4 h-4" /> Retirer
                </button>
              </div>
            </div>
          </div>
          <input type="file" ref="coverInput" @change="onCoverChange" accept=".png,.jpg,.jpeg,.webp" class="hidden" />
        </div>

        <!-- LIEN EXT -->
        <div class="flex flex-col gap-2">
          <label class="text-[10px] font-bold uppercase tracking-tighter text-gray-500 mb-1">
            Lien YouTube / SoundCloud
          </label>
          
          <div class="flex gap-2">
            <!-- Input pour modifier le lien -->
            <input 
              v-model="editData.lien_ext" 
              class="flex-1 bg-black/40 border border-gray-700 rounded-lg p-3 text-m font-mono text-white focus:ring-1 focus:ring-blue-500 focus:outline-none" 
              placeholder="https://www.youtube.com/..."
            />
            
            <!-- BOUTON DE VISUALISATION EXTERNE -->
            <!-- On utilise une balise <a> pour que le navigateur gère nativement l'ouverture -->
            <a 
              v-if="editData.lien_ext && editData.lien_ext.startsWith('http')"
              :href="editData.lien_ext" 
              target="_blank" 
              class="bg-gray-800 p-3 rounded-lg hover:bg-gray-700 transition-colors flex items-center justify-center border border-gray-700 group"
              title="Ouvrir le lien dans un nouvel onglet"
            >
              <ExternalLinkIcon class="w-4 h-4 text-blue-400 group-hover:scale-110 transition-transform" />
            </a>
            
            <!-- Bouton grisé si le lien est vide -->
            <div 
              v-else
              class="bg-gray-900/50 p-3 rounded-lg border border-gray-800 cursor-not-allowed"
            >
              <ExternalLinkIcon class="w-4 h-4 text-gray-700" />
            </div>
          </div>
        </div>
      </section>

      <!-- 4. STATS -->
      <section class="bg-[#1e1e1e] p-5 rounded-2xl border border-gray-800 grid grid-cols-2 gap-4">
        <div class="flex flex-col gap-1">
          <label class="text-[10px] font-bold uppercase tracking-tighter text-gray-500 mb-1">Likes</label>
          <input type="number" v-model="editData.liked_musiques" class="w-full bg-black/40 border border-gray-700 rounded-lg p-3 text-m text-white" />
        </div>
        <div class="flex flex-col gap-1">
          <label class="text-[10px] font-bold uppercase tracking-tighter text-gray-500 mb-1">Vues</label>
          <input type="number" v-model="editData.vues" class="w-full bg-black/40 border border-gray-700 rounded-lg p-3 text-m text-white" />
        </div>
      </section>

      <!-- 5. ZONE DANGEREUSE -->
      <section class="bg-red-500/5 p-5 rounded-2xl border border-red-500/20 flex flex-col sm:flex-row sm:items-center gap-4">
        <div class="flex-1">
          <h2 class="font-bold text-red-300">Supprimer ce son</h2>
          <p class="text-xs text-gray-400 mt-1">Définitif : le son, son fichier audio et sa pochette sont effacés, et il disparaît des likes et playlists. Pour le retirer temporairement, choisis plutôt le statut « Masqué ».</p>
        </div>
        <button
          @click="deleteTrack"
          :disabled="isDeleting"
          class="inline-flex items-center justify-center gap-2 bg-red-500/15 hover:bg-red-500/25 text-red-300 font-bold px-4 py-3 rounded-xl disabled:opacity-50"
        >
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
import { ArrowLeft as ArrowLeftIcon, Star as StarIcon, Save as SaveIcon, Upload as UploadIcon, Image as ImageIcon, ExternalLink as ExternalLinkIcon, Trash2 as Trash2Icon } from 'lucide-vue-next'
import { apiFetch, mediaUrl } from '@/utils/api'
import type { Organisation } from '@/types'
import OrganisationField from '@/components/OrganisationField.vue'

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
const featuredTrackIds = ref<number[]>([])

// Refs pour les fichiers locaux
const audioInput = ref<HTMLInputElement | null>(null)
const coverInput = ref<HTMLInputElement | null>(null)
const newAudioFile = ref<File | null>(null)
const newCoverFile = ref<File | null>(null)

const isVedette = computed(() => Boolean(track.value && featuredTrackIds.value.includes(Number(track.value.id))))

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

async function fetchFeaturedTracks() {
  try {
    const response = await apiFetch(`/sons/admin/vedettes`)
    if (!response.ok) throw new Error('Erreur réseau')
    const data = await response.json()
    featuredTrackIds.value = Array.isArray(data)
      ? data.map((item: any) => Number(item.id ?? item.musique_id ?? item))
      : []
  } catch (error) {
    console.error('Impossible de charger les titres vedettes :', error)
  }
}

async function fetchAllTracks() {
  try {
    const response = await apiFetch(`/sons/admin/all`)
    if (!response.ok) throw new Error('Erreur réseau')

    const data = await response.json()
    allTracks.value = Array.isArray(data) ? data : []
    console.log('Toutes les musiques chargées :', allTracks.value)
  } catch (error) {
    console.error('Impossible de charger les musiques :', error)
  }
}

onMounted(async () => {
  await fetchOrganisations()
  await fetchFeaturedTracks()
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

// Enregistré tout de suite (indépendant du bouton « Enregistrer »)
async function handleVedetteToggle() {
  if (!track.value) return
  const trackId = Number(track.value.id)
  const wasVedette = isVedette.value
  try {
    const res = await apiFetch(`/sons/${trackId}/vedette`, { method: wasVedette ? 'DELETE' : 'PUT' })
    if (!res.ok) throw new Error(await apiErrorMessage(res))
    featuredTrackIds.value = wasVedette
      ? featuredTrackIds.value.filter((id) => id !== trackId)
      : [...featuredTrackIds.value, trackId]
  } catch (error) {
    alert((error as Error).message)
  }
}

const isDeleting = ref(false)

async function deleteTrack() {
  if (!track.value) return
  if (!confirm(`Supprimer définitivement « ${track.value.titre} » ?`)) return
  isDeleting.value = true
  try {
    const res = await apiFetch(`/sons/${track.value.id}`, { method: 'DELETE' })
    if (!res.ok && res.status !== 404) throw new Error(`Erreur ${res.status}`)
    router.push('/moderation')
  } catch (error) {
    console.error(error)
    alert('La suppression a échoué, réessaie plus tard.')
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
    alert('Musique mise à jour dans la base de données !')
    router.back()
  } catch (error) {
    console.error('Erreur lors de la sauvegarde :', error)
    alert('La sauvegarde a échoué. Vérifiez la console.')
  }
}
</script>