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
          <select v-model="editData.statut" class="w-full bg-black/40 border border-orange-500/30 rounded-lg p-3 text-m text-white focus:ring-1 focus:ring-orange-500 focus:outline-none transition-all">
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
          <select v-model="editData.organisation_id" class="w-full bg-black/40 border border-gray-700 rounded-lg p-3 text-m text-white">
            <option v-for="org in organisations" :key="org.id" :value="String(org.id)">{{ org.nom }}</option>
          </select>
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
          <label class="text-[10px] font-bold uppercase tracking-tighter text-gray-500">Pochette (.png / .jpg)</label>
          <div class="flex gap-2">
            <input v-model="editData.cover_img" class="flex-1 bg-black/40 border border-gray-700 rounded-lg p-3 text-m font-mono text-white focus:ring-1 focus:ring-purple-500 focus:outline-none" />
            <button @click="triggerCover" type="button" class="bg-gray-800 p-3 rounded-lg hover:bg-gray-700 transition-colors">
              <ImageIcon class="w-4 h-4 text-purple-400" />
            </button>
          </div>
          <input type="file" ref="coverInput" @change="onCoverChange" accept="image/*" class="hidden" />
          <p v-if="newCoverFile" class="text-[10px] text-purple-400 italic font-bold">Nouvelle image sélectionnée : {{ newCoverFile.name }}</p>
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
              <ExternalLink class="w-4 h-4 text-blue-400 group-hover:scale-110 transition-transform" />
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
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft as ArrowLeftIcon, Star as StarIcon, Save as SaveIcon, Upload as UploadIcon, Image as ImageIcon, ExternalLink } from 'lucide-vue-next'
import { apihost } from '@/utils/api'

interface OrganisationOption {
  id: number
  nom: string
}

interface TrackFormData {
  titre: string
  organisation_id: string
  fichier: string
  lien_ext: string
  cover_img: string
  statut: string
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
  cover_img?: string | null
  status?: string
  statut?: string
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
  organisation_id: '',
  fichier: '',
  lien_ext: '',
  cover_img: '',
  statut: 'en_attente',
  liked_musiques: 0,
  vues: 0
})
const organisations = ref<OrganisationOption[]>([])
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
    organisation_id: String(trackData.organisation_id ?? ''),
    fichier: trackData.audio_url ?? trackData.fichier ?? '',
    lien_ext: trackData.lien_ext ?? '',
    cover_img: trackData.cover ?? trackData.cover_img ?? '',
    statut: trackData.status ?? trackData.statut ?? 'en_attente',
    liked_musiques: trackData.liked ?? trackData.liked_musiques ?? 0,
    vues: trackData.vues ?? 0
  }
}

async function fetchOrganisations() {
  try {
    const response = await fetch(`${apihost}/organisations/list`)
    if (!response.ok) throw new Error('Erreur réseau')
    const data = await response.json()
    organisations.value = Array.isArray(data) ? data : []
  } catch (error) {
    console.error('Impossible de charger les organisations :', error)
  }
}

async function fetchFeaturedTracks() {
  try {
    const response = await fetch(`${apihost}/sons/vedettes`)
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
    const response = await fetch(`${apihost}/sons/all`)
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
    editData.value.cover_img = file.name
  }
}

function handleVedetteToggle() {
  if (!track.value) return

  const trackId = Number(track.value.id)
  const index = featuredTrackIds.value.indexOf(trackId)

  if (index >= 0) {
    featuredTrackIds.value.splice(index, 1)
  } else {
    featuredTrackIds.value.push(trackId)
  }
}

async function saveChanges() {
  if (!track.value) return

  try {
    const formData = new FormData()
    formData.append('titre', editData.value.titre)
    formData.append('organisation_id', String(editData.value.organisation_id || 0))
    formData.append('lien_ext', editData.value.lien_ext || '')
    formData.append('status', editData.value.statut)
    formData.append('liked', String(editData.value.liked_musiques))
    formData.append('vues', String(editData.value.vues))

    if (newAudioFile.value) {
      formData.append('audio_file', newAudioFile.value)
    }
    if (newCoverFile.value) {
      formData.append('cover_file', newCoverFile.value)
    }

    const response = await fetch(`${apihost}/sons/${track.value.id}`, {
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