<template>
  <!-- 
    min-h-full : s'assure que le conteneur fait toute la hauteur de la zone d'affichage
    md:flex : active le mode flex sur ordi
    md:items-center : centre verticalement
    md:justify-center : centre horizontalement
  -->
  <div class="p-8 md:m-5 min-h-full md:flex md:items-center md:justify-center pb-32 lg:pb-8">
    <!-- On enveloppe le contenu dans une div qui définit la largeur max -->
    <div class="w-full max-w-2xl">
        
      <!-- 1. En-tête avec Icône Dégradée et Surcharge -->
      <div class="flex items-center gap-4 mb-6">
        <PlusCircle class="w-7 h-7 stroke-[url(#spotifint-gradient)]" />
        <h1 class="text-2xl font-black text-white tracking-tighter">Ajouter un titre</h1>
      </div>

      <!-- 2. Bloc Info Délais -->
      <div class="flex items-center gap-3 border border-gray-800 p-4 rounded-2xl mb-8">
        <Info class="w-5 h-5 text-gray-400 shrink-0" />
        <p class="text-xs text-gray-300 leading-tight">
          Le délais d'ajout du son est de 2-3j après validation par la modération. 
          Tout contenu inapproprié sera banni.
        </p>
      </div>

      <!-- 3. Formulaire -->
      <form @submit.prevent="handleSubmit" class="flex flex-col gap-6">
        
        <!-- Section Upload Audio (Lien ou Fichier) -->
        <div class="flex flex-col gap-3">
          <label class="text-[10px] font-bold uppercase tracking-widest text-gray-500 ml-1">Source du morceau (obligatoire)</label>
          <div class="flex flex-col lg:flex-row items-center gap-3">
            <input 
              type="text" 
              placeholder="Lien youtube / SoundCloud" 
              v-model="linkUrl"
              @input="audioFile = null"
              class="w-full lg:flex-1 bg-[#242424] border border-gray-700 rounded-xl p-4 text-white focus:ring-2 focus:ring-blue-500 focus:outline-none transition-all placeholder:text-gray-600"
            />
            <span class="text-gray-500 text-sm font-bold uppercase italic">ou</span>
            <button 
              type="button" 
              @click="triggerAudioUpload"
              class="w-full lg:w-auto bg-[#242424] border border-gray-700 rounded-xl px-6 py-4 text-xs font-black text-white hover:bg-[#333] transition-all whitespace-nowrap flex items-center justify-center gap-2"
              :class="audioFile ? 'border-blue-500 text-blue-400' : ''"
            >
              <Upload class="w-4 h-4" />
              {{ audioFile ? 'Fichier sélectionné' : 'Ajouter un fichier' }}
            </button>
          </div>
          <input type="file" ref="audioInputRef" @change="handleAudioFile" accept="audio/*,video/*" class="hidden" />
          
          <!-- Feedback fichier -->
          <transition name="fade">
            <p v-if="audioFile" class="text-xs text-blue-400 font-bold px-1 flex items-center gap-2">
              <Check class="w-4 h-4" /> {{ audioFile.name }}
            </p>
          </transition>
        </div>

        <!-- Informations Textuelles -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div class="flex flex-col gap-2 lg:col-span-2">
            <input 
              type="text" 
              placeholder="Nom du son (obligatoire)" 
              v-model="trackName" 
              required
              class="w-full bg-[#242424] border border-gray-700 rounded-xl p-4 text-white focus:ring-2 focus:ring-blue-500 focus:outline-none placeholder:text-gray-600" 
            />
          </div>
          
          <select 
            v-model="selectedAssociation" 
            required
            class="w-full bg-[#242424] border border-gray-700 rounded-xl p-4 text-white focus:ring-2 focus:ring-blue-500 focus:outline-none invalid:text-gray-600"
          >
            <option :value="null" disabled selected>Association parente</option>
            <option v-for="asso in association" :key="asso.id" :value="asso.id">
              {{ asso.nom }}
            </option>
          </select>
          
          <select 
            v-model="selectedClub" 
            :disabled="!selectedAssociation || clubs.length === 0"
            class="w-full bg-[#242424] border border-gray-700 rounded-xl p-4 text-white focus:ring-2 focus:ring-blue-500 focus:outline-none disabled:opacity-20 disabled:cursor-not-allowed invalid:text-gray-600"
          >
            <option :value="null" disabled selected>Club / Liste / Mandat (optionnel)</option>
            <option v-for="club in clubs" :key="club.id" :value="club.id">
              {{ club.nom }}
            </option>
          </select>
          <input 
            type="year" 
            placeholder="Année (AAAA)" 
            v-model="year" 
            required 
            min="1980" 
            :max="new Date().getFullYear()"
            class="w-full bg-[#242424] border border-gray-700 rounded-xl p-4 text-white focus:ring-2 focus:ring-blue-500 focus:outline-none placeholder:text-gray-600" 
          />
        </div>

        <!-- Upload de la cover -->
        <div class="flex flex-col gap-2">
          <button 
            type="button"
            @click="triggerCoverUpload"
            class="w-full border-2 border-dashed border-gray-700 rounded-2xl py-8 flex flex-col items-center justify-center gap-3 text-gray-500 hover:border-blue-500/50 hover:bg-blue-500/5 transition-all group"
          >
            <Image class="w-8 h-8 group-hover:text-blue-400 transition-colors" />
            <span class="text-sm font-bold uppercase tracking-widest">
              {{ coverFile ? 'Changer la pochette' : 'Ajouter une cover' }}
            </span>
            <span class="text-[10px] text-gray-600 italic">(Format carré 1:1 conseillé)</span>
          </button>
          <input type="file" ref="coverInputRef" @change="handleCoverFile" accept="image/*" class="hidden" />
          
          <transition name="fade">
            <p v-if="coverFile" class="text-[11px] text-blue-400 font-black text-center uppercase tracking-widest">
              ✓ Image prête : {{ coverFile.name }}
            </p>
          </transition>
        </div>

        <!-- Bouton Soumettre dynamique -->
        <div class="mt-4">
          <button 
            type="submit"
            :disabled="!isFormValid"
            class="w-full bg-gradient-to-r from-[#2566EB] to-[#22CBEE] text-white font-black py-5 rounded-2xl shadow-l shadow-blue-600/20 active:scale-[0.98] transition-all uppercase tracking-[0.3em] text-sm"
            :class="!isFormValid ? 'opacity-20 grayscale cursor-not-allowed' : 'hover:brightness-110'"
          >
            Soumettre
          </button>
        </div>

      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useMusicStore } from '../stores/musicStore'
import { 
  PlusCircle, 
  Info, 
  Plus, 
  Upload, 
  Check,
  Image 
} from 'lucide-vue-next'
import {apihost} from '@/utils/api'


const store = useMusicStore()

// --- ETAT ---
const linkUrl = ref('')
const trackName = ref('')
const selectedAssociation = ref<number | null>(null)
const selectedClub = ref<number | null>(null)
const mandat = ref('')
const association = ref()
const year = ref<number>(new Date().getFullYear())

const audioFile = ref<File | null>(null)
const coverFile = ref<File | null>(null)
const audioInputRef = ref<HTMLInputElement | null>(null)
const coverInputRef = ref<HTMLInputElement | null>(null)

// --- LOGIQUE DE VALIDATION ---
const isSourceProvided = computed(() => linkUrl.value.trim() !== '' || audioFile.value !== null)
const isFormValid = computed(() => {
  return isSourceProvided.value && 
         trackName.value.trim().length > 1 && 
         selectedAssociation.value !== null
})

// --- ACTIONS ---
const triggerAudioUpload = () => audioInputRef.value?.click()
const triggerCoverUpload = () => coverInputRef.value?.click()

const handleAudioFile = (e: Event) => {
  const files = (e.target as HTMLInputElement).files
  if (files && files[0]) {
    audioFile.value = files[0]
    linkUrl.value = '' // Vider le lien si un fichier est choisi
  }
}
const handleCoverFile = (e: Event) => {
  const files = (e.target as HTMLInputElement).files
  if (files && files[0]) coverFile.value = files[0]
}

// --- ORGANISATIONS DYNAMIQUES ---
const clubs = computed(() => {
  if (!selectedAssociation.value) return []
  return store.organisations.filter(org => 
    org.parent_id === selectedAssociation.value && (org.type === 'club' || org.type === 'liste')
  )
})

const handleSubmit = () => {
  if (!isFormValid.value) return
  
  alert("Transmission en cours vers les serveurs Spotif'INT...")
  // Ici appel API futur
}

async function getAssociations() {
    const response = await fetch(`${apihost}/organisations/parents`);
    const associations = await response.json();
    
    const selectParent = document.getElementById('select-parent');
    associations.forEach(p => {
        selectParent.innerHTML += `<option value="${p.id}">${p.nom}</option>`;
    });
}

async function onParentChange(parentId : number) {
    // 1. Charger les clubs
    const respClubs = await fetch(`${apihost}/organisations/${parentId}/enfants?type_filtre=club`);
    const clubs = await respClubs.json();
    
    // 2. Charger les mandats/listes
    const respAutres = await fetch(`${apihost}/organisations/${parentId}/enfants`);
    const autres = await respAutres.json();
    
}
onMounted(async () => {
  await getAssociations();
})
</script>

<style scoped>
.fade-enter-active, .fade-leave-active { transition: opacity 0.3s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>