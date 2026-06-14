<template>
  <div class="p-8 pb-32" v-if="track">
    <!-- Header -->
    <header class="flex items-center gap-3 mb-8">
      <button @click="router.back()" class="p-2 -ml-2 hover:bg-white/5 rounded-full transition-colors">
        <ArrowLeftIcon class="w-7 h-7 text-white" />
      </button>
      <h1 class="text-xl font-bold text-white">Éditer : {{ track.titre }}</h1>
    </header>

    <div class="flex flex-col gap-6">
      
      <!-- 1. ACTIONS RAPIDES -->
      <section class="grid grid-cols-1 gap-4">
        <div class="bg-[#1e1e1e] p-4 rounded-xl flex items-center justify-between border border-gray-800 shadow-sm">
          <div class="flex items-center gap-3">
            <div :class="isVedette ? 'bg-yellow-500/20 p-2 rounded-lg' : 'bg-gray-800 p-2 rounded-lg'">
                <StarIcon class="w-5 h-5" :class="isVedette ? 'text-yellow-400 fill-current' : 'text-gray-500'" />
            </div>
            <span class="font-bold text-sm text-white">Mettre en Vedette</span>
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
          <select v-model="editData.statut" class="w-full bg-black/40 border border-orange-500/30 rounded-lg p-3 text-sm text-white focus:ring-1 focus:ring-orange-500 focus:outline-none transition-all">
            <option value="en_attente">⏳ En attente</option>
            <option value="validee">🟢 Validée</option>
            <option value="refusee">🔴 Refusée</option>
            <option value="masqué">🔘 Masquée</option>
          </select>
        </div>
      </section>

      <!-- 2. INFORMATIONS GÉNÉRALES -->
      <section class="bg-[#1e1e1e] p-5 rounded-2xl border border-gray-800 flex flex-col gap-4">
        <h2 class="text-[10px] font-bold uppercase tracking-widest text-blue-500 mb-2">Détails</h2>
        
        <div class="flex flex-col gap-1">
          <label class="text-[10px] font-bold uppercase tracking-tighter text-gray-500 mb-1">Titre</label>
          <input v-model="editData.titre" class="w-full bg-black/40 border border-gray-700 rounded-lg p-3 text-sm text-white focus:ring-1 focus:ring-blue-500 focus:outline-none" />
        </div>

        <div class="flex flex-col gap-1">
          <label class="text-[10px] font-bold uppercase tracking-tighter text-gray-500 mb-1">Organisation</label>
          <select v-model="editData.auteur" class="w-full bg-black/40 border border-gray-700 rounded-lg p-3 text-sm text-white">
            <option v-for="org in store.organisations" :key="org.id" :value="String(org.id)">{{ org.nom }}</option>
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
            <input v-model="editData.fichier" class="flex-1 bg-black/40 border border-gray-700 rounded-lg p-3 text-[10px] font-mono text-white focus:ring-1 focus:ring-purple-500 focus:outline-none" />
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
            <input v-model="editData.cover_img" class="flex-1 bg-black/40 border border-gray-700 rounded-lg p-3 text-[10px] font-mono text-white focus:ring-1 focus:ring-purple-500 focus:outline-none" />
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
              class="flex-1 bg-black/40 border border-gray-700 rounded-lg p-3 text-[10px] font-mono text-white focus:ring-1 focus:ring-blue-500 focus:outline-none" 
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
          <input type="number" v-model="editData.liked_musiques" class="w-full bg-black/40 border border-gray-700 rounded-lg p-3 text-sm text-white" />
        </div>
        <div class="flex flex-col gap-1">
          <label class="text-[10px] font-bold uppercase tracking-tighter text-gray-500 mb-1">Vues</label>
          <input type="number" v-model="editData.vues" class="w-full bg-black/40 border border-gray-700 rounded-lg p-3 text-sm text-white" />
        </div>
      </section>

      <!-- SAUVEGARDER -->
      <div class="fixed bottom-20 left-0 w-full px-4 z-50">
        <button 
            @click="saveChanges" 
            class="w-full bg-blue-600 hover:bg-blue-500 text-white font-bold py-4 rounded-xl shadow-2xl shadow-blue-600/40 transition-all flex items-center justify-center gap-2 uppercase tracking-widest text-xs"
        >
            <SaveIcon class="w-5 h-5" />
            Sauvegarder en base de données
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useMusicStore, type Musique } from '../../stores/musicStore'
import { ArrowLeft as ArrowLeftIcon, Star as StarIcon, Save as SaveIcon, Upload as UploadIcon, Image as ImageIcon, CircleCheckBig, CircleDashed, Clock, Ban, Circle, ExternalLink } from 'lucide-vue-next'
import {apihost} from '@/utils/api'

const route = useRoute()
const router = useRouter()
const store = useMusicStore()

const track = ref<Musique | null>(null)
const editData = ref({
    titre: '',
    auteur: '',
    fichier: '',
    lien_ext: '',
    cover_img: '',
    statut: '',
    uploarder_name: '',
    liked_musiques: 0,
    vues: 0
})

// Refs pour les fichiers locaux
const audioInput = ref<HTMLInputElement | null>(null)
const coverInput = ref<HTMLInputElement | null>(null)
const newAudioFile = ref<File | null>(null)
const newCoverFile = ref<File | null>(null)

const isVedette = computed(() => track.value ? store.vedettes.includes(track.value.id) : false)

const allTracks = ref([])

// 2. Fonction pour appeler ton API
async function fetchAllTracks() {
  try {
    // Note : On utilise l'URL de ton API (ajuste le port si besoin)
    const response = await fetch(`${apihost}/sons/all`)
    if (!response.ok) throw new Error('Erreur réseau')
    
    const data = await response.json()
    allTracks.value = data // On remplit notre variable
    console.log("Toutes les musiques chargées :", allTracks.value)
  } catch (error) {
    console.error("Impossible de charger les musiques :", error)
  }
}

onMounted(() => {
  const trackId = Number(route.params.id)
  const foundTrack = allTracks.value.find(t => t.id === trackId)
  if (foundTrack) {
    track.value = foundTrack
    editData.value = { ...foundTrack }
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
        // On met à jour visuellement le chemin par défaut (simulation)
        editData.value.fichier = `uploads/audio/${file.name}`
    }
}

const onCoverChange = (e: Event) => {
    const file = (e.target as HTMLInputElement).files?.[0]
    if (file) {
        newCoverFile.value = file
        editData.value.cover_img = `uploads/covers/${file.name}`
    }
}

function handleVedetteToggle() {
  if (track.value) store.toggleVedette(track.value.id)
}

function saveChanges() {
  if (track.value) {
    Object.assign(track.value, editData.value)
    alert("Données et chemins de fichiers mis à jour !")
    router.back()
  }
}
</script>