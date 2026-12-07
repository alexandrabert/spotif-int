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
      <div class="page-heading">
        <PlusCircle class="page-heading__icon page-heading__icon--gradient" />
        <h1 class="page-title page-title--section">Ajouter un titre</h1>
      </div>

      <!-- 2. Bloc Info Délais -->
      <div class="flex items-center gap-3 border border-gray-800 p-4 rounded-2xl mb-8">
        <Info class="w-5 h-5 text-gray-400 shrink-0" />
        <p class="text-xs text-gray-300 leading-tight">
          Ton son sera visible après validation par la modération (2-3 jours).
          Tout contenu inapproprié sera supprimé.
        </p>
      </div>

      <!-- Confirmation d'envoi -->
      <div v-if="submittedTitle" class="flex flex-col items-center text-center gap-4 border border-green-500/30 bg-green-500/5 p-8 rounded-2xl">
        <CircleCheck class="w-12 h-12 text-green-400" />
        <p class="font-bold text-lg">Merci, « {{ submittedTitle }} » est en attente de validation !</p>
        <p class="text-sm text-gray-400">Tu peux suivre son statut depuis ton profil.</p>
        <div class="flex flex-wrap justify-center gap-3 mt-2">
          <button type="button" @click="submittedTitle = ''" class="bg-[#242424] hover:bg-[#333] rounded-xl px-5 py-3 text-sm font-bold">
            Proposer un autre son
          </button>
          <button type="button" @click="router.push('/profil')" class="bg-gradient-to-r from-[#2566EB] to-[#22CBEE] rounded-xl px-5 py-3 text-sm font-bold">
            Voir mes propositions
          </button>
        </div>
      </div>

      <!-- 3. Formulaire -->
      <form v-else @submit.prevent="handleSubmit" class="flex flex-col gap-6">
        
        <!-- Section Upload Audio (Lien ou Fichier) -->
        <div class="flex flex-col gap-3">
          <label class="text-[10px] font-bold uppercase tracking-widest text-gray-500 ml-1">Source du morceau (obligatoire)</label>
          <div class="flex flex-col lg:flex-row items-center gap-3">
            <input 
              type="text" 
              placeholder="Lien YouTube / SoundCloud" 
              v-model="linkUrl"
              class="w-full lg:flex-1 bg-[#242424] rounded-xl p-4 text-white focus:ring-2 focus:ring-blue-500 focus:outline-none transition-all placeholder:text-gray-600"
            />
            <span class="text-gray-500 text-sm font-bold uppercase italic">ou</span>
            <button 
              type="button" 
              @click="triggerAudioUpload"
              class="w-full lg:w-auto bg-[#242424] rounded-xl px-6 py-4 text-xs font-black text-white hover:bg-[#333] transition-all whitespace-nowrap flex items-center justify-center gap-2"
              :class="audioFile ? 'border-blue-500 text-blue-400' : ''"
            >
              <Upload class="w-4 h-4" />
              {{ audioFile ? 'Fichier sélectionné' : 'Ajouter un fichier' }}
            </button>
          </div>
          <input type="file" ref="audioInputRef" @change="handleAudioFile" :accept="AUDIO_ACCEPT" class="hidden" />
          <p v-if="linkHint" class="text-xs text-amber-400 px-1">{{ linkHint }}</p>
          <p v-else class="text-[11px] text-gray-500 px-1">
            Lien : converti en MP3 après validation ({{ MAX_DURATION_MIN }} min max) · Fichier : mp3, m4a, ogg, wav, flac… ({{ MAX_AUDIO_MB }} Mo max)
          </p>
          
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
              maxlength="120"
              class="w-full bg-[#242424] rounded-xl p-4 text-white focus:ring-2 focus:ring-blue-500 focus:outline-none placeholder:text-gray-600" 
            />
          </div>
          
          <div class="flex flex-col gap-2 lg:col-span-2">
            <OrganisationField
              v-model="organisationId"
              :organisations="organisations"
              placeholder="Association ou club (obligatoire) : tape pour chercher"
              input-class="bg-[#242424] rounded-xl p-4 text-white focus:ring-2 focus:ring-blue-500 focus:outline-none placeholder:text-gray-600"
              select-class="w-full bg-[#242424] rounded-xl p-4 text-white focus:ring-2 focus:ring-blue-500 focus:outline-none"
            />
            <p class="text-xs text-gray-500 px-1">
              Si le son vient d'un mandat ou d'une liste (ex. INTv › Pinia Crewlada, BDE › Irkall), choisis-le dans le 2e champ.
            </p>
          </div>
        </div>

        <!-- Cover (facultative) -->
        <div class="flex flex-col gap-3">
          <label class="text-[10px] font-bold uppercase tracking-widest text-gray-500 ml-1">Cover (facultative)</label>

          <div v-if="coverPreview" class="flex items-center gap-4 bg-[#242424] rounded-2xl p-3">
            <!-- Même recadrage carré que sur le site -->
            <img :src="coverPreview" alt="Aperçu de la cover" class="w-24 h-24 rounded-xl object-cover shrink-0" />
            <div class="flex flex-col gap-2 min-w-0">
              <span class="text-sm font-bold truncate">{{ coverFile?.name }}</span>
              <div class="flex flex-wrap gap-2">
                <button type="button" @click="triggerCoverUpload" class="inline-flex items-center gap-1.5 text-xs font-bold bg-[#333] hover:bg-[#444] rounded-lg px-3 py-2">
                  <Image class="w-4 h-4" aria-hidden="true" /> Changer
                </button>
                <button type="button" @click="removeCover" class="inline-flex items-center gap-1.5 text-xs font-bold text-red-400 hover:bg-red-500/10 rounded-lg px-3 py-2">
                  <Trash2 class="w-4 h-4" aria-hidden="true" /> Retirer
                </button>
              </div>
            </div>
          </div>

          <button
            v-else
            type="button"
            @click="triggerCoverUpload"
            class="w-full border-2 border-dashed border-gray-700 rounded-2xl py-8 flex flex-col items-center justify-center gap-3 text-gray-500 hover:border-blue-500/50 hover:bg-blue-500/5 transition-all group"
          >
            <Image class="w-8 h-8 group-hover:text-blue-400 transition-colors" />
            <span class="text-sm font-bold uppercase tracking-widest">Ajouter une cover</span>
            <span class="text-[10px] text-gray-600 italic">png, jpg, webp · {{ MAX_IMAGE_MB }} Mo max · recadrée en carré</span>
          </button>
          <input type="file" ref="coverInputRef" @change="handleCoverFile" :accept="IMAGE_ACCEPT" class="hidden" />

          <p class="flex items-start gap-2 text-xs text-amber-300/90 bg-amber-500/10 border border-amber-500/20 rounded-xl p-3">
            <Info class="w-4 h-4 shrink-0 mt-px" aria-hidden="true" />
            <span>
              Une fois le son envoyé, sa cover ne peut plus être changée : pour la modifier ou la retirer, il faudra le demander à un admin.
              Sans cover, c'est le logo de l'organisation qui s'affiche.
            </span>
          </p>
        </div>

        <p v-if="errorMessage" role="alert" class="text-sm text-red-400 bg-red-500/10 border border-red-500/30 rounded-xl p-3">
          {{ errorMessage }}
        </p>

        <!-- Bouton Soumettre dynamique -->
        <div class="mt-4">
          <button 
            type="submit"
            :disabled="!isFormValid"
            class="w-full bg-gradient-to-r from-[#2566EB] to-[#22CBEE] text-white font-black py-5 rounded-2xl shadow-l shadow-blue-600/20 active:scale-[0.98] transition-all uppercase tracking-[0.3em] text-sm"
            :class="!isFormValid ? 'opacity-20 grayscale cursor-not-allowed' : 'hover:brightness-110'"
          >
            {{ isSubmitting ? 'Envoi en cours…' : 'Soumettre' }}
          </button>
        </div>

      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import { useRouter } from 'vue-router'
import { PlusCircle, Info, Upload, Check, Image, CircleCheck, Trash2 } from 'lucide-vue-next'
import { apiFetch } from '@/utils/api'
import type { Organisation } from '@/types'
import OrganisationField from '@/components/OrganisationField.vue'
import { loadOrganisations } from '@/utils/organisations'

const router = useRouter()

// Mêmes règles que le backend (services/uploads.py, services/links.py)
const AUDIO_ACCEPT = '.mp3,.m4a,.aac,.ogg,.opus,.wav,.flac,.webm'
const IMAGE_ACCEPT = '.png,.jpg,.jpeg,.webp'
const MAX_AUDIO_MB = 30
const MAX_IMAGE_MB = 5
const MAX_DURATION_MIN = 15

// --- ETAT ---
const organisations = ref<Organisation[]>([])
const linkUrl = ref('')
const trackName = ref('')
// Le son est rattaché au mandat / à la liste si choisi(e), sinon à l'association ou au club
const organisationId = ref<number | null>(null)

const audioFile = ref<File | null>(null)
const coverFile = ref<File | null>(null)
const audioInputRef = ref<HTMLInputElement | null>(null)
const coverInputRef = ref<HTMLInputElement | null>(null)

const isSubmitting = ref(false)
const errorMessage = ref('')
const submittedTitle = ref('')

// Une erreur du serveur concerne le lien envoyé : on l'efface dès qu'il change
watch(linkUrl, () => (errorMessage.value = ''))

// --- VALIDATION ---
function hostname(url: string): string {
  try {
    return new URL(url).hostname.toLowerCase()
  } catch {
    return ''
  }
}
const matches = (host: string, domains: string[]) => domains.some((d) => host === d || host.endsWith(`.${d}`))
const linkHost = computed(() => hostname(linkUrl.value.trim()))
const isYoutubeLink = computed(() => matches(linkHost.value, ['youtube.com', 'youtu.be', 'youtube-nocookie.com']))
const isSoundcloudLink = computed(() => matches(linkHost.value, ['soundcloud.com']))

const linkHint = computed(() => {
  if (!linkUrl.value.trim()) return ''
  if (!isYoutubeLink.value && !isSoundcloudLink.value) return 'Seuls les liens YouTube et SoundCloud sont acceptés.'
  if (isSoundcloudLink.value && linkUrl.value.includes('/sets/')) return "C'est une playlist SoundCloud : mets le lien d'un seul morceau."
  return ''
})

const isSourceProvided = computed(() => audioFile.value !== null || isYoutubeLink.value || isSoundcloudLink.value)
const isFormValid = computed(
  () =>
    isSourceProvided.value &&
    !linkHint.value &&
    trackName.value.trim().length >= 2 &&
    organisationId.value !== null &&
    !isSubmitting.value,
)

// --- FICHIERS ---
const triggerAudioUpload = () => audioInputRef.value?.click()
const triggerCoverUpload = () => coverInputRef.value?.click()

function pickFile(e: Event, maxMb: number, label: string): File | null {
  const file = (e.target as HTMLInputElement).files?.[0] ?? null
  if (file && file.size > maxMb * 1024 * 1024) {
    errorMessage.value = `${label} trop lourd(e) : ${maxMb} Mo maximum.`
    return null
  }
  errorMessage.value = ''
  return file
}
const handleAudioFile = (e: Event) => (audioFile.value = pickFile(e, MAX_AUDIO_MB, 'Fichier audio'))
const handleCoverFile = (e: Event) => {
  const file = pickFile(e, MAX_IMAGE_MB, 'Image')
  if (file) coverFile.value = file // annuler le sélecteur garde la cover déjà choisie
}

// Aperçu local de l'image (rien n'est envoyé avant « Soumettre »)
const coverPreview = ref('')
watch(coverFile, (file) => {
  if (coverPreview.value) URL.revokeObjectURL(coverPreview.value)
  coverPreview.value = file ? URL.createObjectURL(file) : ''
})
onBeforeUnmount(() => coverPreview.value && URL.revokeObjectURL(coverPreview.value))

function removeCover() {
  coverFile.value = null
  if (coverInputRef.value) coverInputRef.value.value = ''
}

// --- ENVOI ---
async function readError(res: Response): Promise<string> {
  try {
    const body = await res.json()
    if (typeof body.detail === 'string') return body.detail
  } catch {
    /* réponse non JSON */
  }
  if (res.status === 401) return 'Ta session a expiré : reconnecte-toi.'
  if (res.status === 413) return 'Fichier trop lourd.'
  return `L'envoi a échoué (erreur ${res.status}), réessaie plus tard.`
}

async function handleSubmit() {
  if (!isFormValid.value || organisationId.value === null) return
  isSubmitting.value = true
  errorMessage.value = ''

  const form = new FormData()
  form.append('titre', trackName.value.trim())
  form.append('organisation_id', String(organisationId.value))
  if (linkUrl.value.trim()) form.append('lien_ext', linkUrl.value.trim())
  if (audioFile.value) form.append('audio_file', audioFile.value)
  if (coverFile.value) form.append('cover_file', coverFile.value)

  try {
    const res = await apiFetch('/sons', { method: 'POST', body: form })
    if (!res.ok) {
      errorMessage.value = await readError(res)
      return
    }
    submittedTitle.value = trackName.value.trim()
    resetForm()
  } catch (error) {
    console.error(error)
    errorMessage.value = 'Serveur injoignable, vérifie ta connexion.'
  } finally {
    isSubmitting.value = false
  }
}

function resetForm() {
  linkUrl.value = ''
  trackName.value = ''
  organisationId.value = null
  audioFile.value = null
  coverFile.value = null
  if (audioInputRef.value) audioInputRef.value.value = ''
  if (coverInputRef.value) coverInputRef.value.value = ''
}

onMounted(async () => {
  try {
    organisations.value = await loadOrganisations()
  } catch (error) {
    console.error('Impossible de charger les organisations :', error)
  }
})
</script>

<style scoped>
.fade-enter-active, .fade-leave-active { transition: opacity 0.3s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>