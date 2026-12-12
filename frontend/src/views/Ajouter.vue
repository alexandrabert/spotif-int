<template>
  <div class="p-8 md:p-12 min-h-full md:flex md:items-center md:justify-center">
    <!-- On enveloppe le contenu dans une div qui définit la largeur max -->
    <div class="w-full max-w-2xl">
        
      <!-- 1. En-tête avec Icône Dégradée et Surcharge -->
      <div class="page-heading">
        <PlusCircle class="page-heading__icon page-heading__icon--gradient" />
        <h1 class="page-title page-title--section">Ajouter&nbsp;:</h1>
      </div>

      <!-- Confirmation d'envoi -->
      <div v-if="submittedTitle" class="flex flex-col items-center text-center gap-4 bg-surface border border-vert p-8 rounded-[2.75rem]">
        <CircleCheck class="w-12 h-12 text-bleu-clair" />
        <p class="font-bold txt-l">Merci, « {{ submittedTitle }} » est en attente de validation !</p>
        <p class="txt-s text-gris-clair">La modération va l'écouter avant de la mettre en ligne.</p>
        <div class="flex flex-wrap justify-center gap-3 mt-2">
          <button type="button" @click="submittedTitle = ''" class="btn-secondary">
            Ajouter une autre musique
          </button>
          <button type="button" @click="router.push('/accueil')" class="btn-primary">
            Voir mes propositions
          </button>
        </div>
      </div>

      <!-- 3. Formulaire : chaque champ apparaît quand le précédent est rempli -->
      <form v-else @submit.prevent="handleSubmit" class="flex flex-col gap-6">

        <!-- Titre -->
        <div class="flex flex-col gap-2">
          <label for="ajout-titre" :class="LABEL_CLASS">Titre du son (obligatoire)</label>
          <input
            id="ajout-titre"
            type="text"
            placeholder="Titre de la musique"
            v-model="trackName"
            required
            maxlength="120"
            class="field p-4"
          />
        </div>

        <!-- Organisation, puis mandat / liste si elle en a -->
        <Transition name="step">
          <OrganisationField
            v-if="step >= 2"
            v-model="organisationId"
            :organisations="organisations"
            structure-label="Organisation (obligatoire)"
            :label-class="LABEL_CLASS"
            placeholder="Asso ou club : tape pour chercher"
            input-class="field p-4"
            select-class="field p-4"
          />
        </Transition>

        <!-- Source : lien ou fichier -->
        <Transition name="step">
          <div v-if="step >= 3" class="flex flex-col gap-2">
            <label for="ajout-lien" :class="LABEL_CLASS">Source du morceau (obligatoire)</label>
            <div class="flex items-stretch gap-3">
              <input
                id="ajout-lien"
                type="text"
                placeholder="Lien YouTube / SoundCloud"
                v-model="linkUrl"
                class="field flex-1 min-w-0 p-4"
              />
              <button
                type="button"
                @click="triggerAudioUpload"
                class="btn-secondary shrink-0 px-4"
                :class="audioFile ? 'border-bleu text-bleu-clair' : ''"
                :aria-label="audioFile ? `Fichier choisi : ${audioFile.name}. Changer de fichier` : 'Envoyer un fichier audio'"
                :title="audioFile ? 'Changer de fichier' : 'Envoyer un fichier'"
              >
                <Check v-if="audioFile" class="w-5 h-5" aria-hidden="true" />
                <Upload v-else class="w-5 h-5" aria-hidden="true" />
              </button>
            </div>
            <input type="file" ref="audioInputRef" @change="handleAudioFile" :accept="AUDIO_ACCEPT" class="hidden" />
            <p v-if="linkHint" class="txt-xs text-orange px-1">{{ linkHint }}</p>
            <p v-else-if="audioFile" class="txt-xs text-bleu-clair font-bold px-1 truncate">{{ audioFile.name }}</p>
            <p v-else class="txt-xs text-gris-clair px-1">
              Lien : converti en MP3<br />
              Fichier : mp3, wav, mp4, mkv… ({{ MAX_AUDIO_MB }} Mo max)
            </p>
          </div>
        </Transition>

        <!-- Cover (facultative) -->
        <Transition name="step">
          <div v-if="step >= 4" class="flex flex-col gap-2">
            <span id="ajout-cover" :class="LABEL_CLASS">Cover (facultative)</span>

            <div v-if="coverPreview" class="flex items-center gap-4 bg-gris-fonce rounded-xl p-3">
              <!-- Même recadrage carré que sur le site -->
              <img :src="coverPreview" alt="Aperçu de la cover" class="w-20 h-20 rounded-lg object-cover shrink-0" />
              <div class="flex flex-col gap-2 min-w-0">
                <span class="txt-s font-bold truncate">{{ coverFile?.name }}</span>
                <div class="flex flex-wrap gap-2">
                  <button type="button" @click="triggerCoverUpload" class="btn-secondary bg-surface">
                    <Image class="w-4 h-4" aria-hidden="true" /> Changer
                  </button>
                  <button type="button" @click="removeCover" class="btn-ghost text-rouge">
                    <Trash2 class="w-4 h-4" aria-hidden="true" /> Retirer
                  </button>
                </div>
              </div>
            </div>

            <button
              v-else
              type="button"
              aria-labelledby="ajout-cover"
              @click="triggerCoverUpload"
              class="field p-4 flex items-center gap-3 text-left text-gris-clair"
            >
              <Image class="w-5 h-5 shrink-0" aria-hidden="true" />
              <span class="flex-1">Ajouter une cover</span>
              <Upload class="w-5 h-5 shrink-0" aria-hidden="true" />
            </button>
            <input type="file" ref="coverInputRef" @change="handleCoverFile" :accept="IMAGE_ACCEPT" class="hidden" />
            <p class="txt-xs text-gris-clair px-1">
              Format carré 1:1 · png, jpg ou webp · {{ MAX_IMAGE_MB }} Mo max<br />
              Sans cover, le logo de l'organisation s'affiche. Une fois envoyée, seul un admin peut la changer.
            </p>
          </div>
        </Transition>

        <p v-if="errorMessage" role="alert" class="txt-s text-rouge bg-rouge/10 border border-rouge/30 rounded-xl p-3">
          {{ errorMessage }}
        </p>

        <!-- Envoi + délais de validation -->
        <Transition name="step">
          <div v-if="step >= 4" class="flex flex-col gap-4 mt-2">
            <button
              type="submit"
              :disabled="!isFormValid"
              class="btn-primary w-full py-5 uppercase tracking-[0.3em]"
            >
              {{ isSubmitting ? 'Envoi en cours…' : 'Soumettre' }}
            </button>
            <div class="flex items-center gap-3 border border-gris-fonce p-4 rounded-xl">
              <Info class="w-5 h-5 text-gris-clair shrink-0" aria-hidden="true" />
              <p class="txt-xs text-white leading-tight">
                Ta musique sera visible après validation par la modération (2-3 jours).
                Tout contenu inapproprié sera supprimé.
              </p>
            </div>
          </div>
        </Transition>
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
const AUDIO_ACCEPT = '.mp3,.m4a,.aac,.ogg,.opus,.wav,.flac,.webm,.mp4,.mkv,.mov'
const IMAGE_ACCEPT = '.png,.jpg,.jpeg,.webp'
const MAX_AUDIO_MB = 30
const MAX_IMAGE_MB = 5
const LABEL_CLASS = 'txt-xs font-bold uppercase tracking-widest text-gris-clair ml-1'

// --- ETAT ---
const organisations = ref<Organisation[]>([])
const linkUrl = ref('')
const trackName = ref('')
// La musique est rattachée au mandat / à la liste si choisi(e), sinon à l'association ou au club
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
  if (isSoundcloudLink.value && linkUrl.value.includes('/sets/')) return "C'est une playlist SoundCloud : mets le lien d'une seule musique."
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

// --- ÉTAPES ---
// 1 titre · 2 organisation · 3 source · 4 cover + envoi. On n'en referme jamais une déjà ouverte.
const step = ref(1)
const reachedStep = computed(() => {
  if (trackName.value.trim().length < 2) return 1
  if (organisationId.value === null) return 2
  if (!isSourceProvided.value || linkHint.value) return 3
  return 4
})
watch(reachedStep, (value) => (step.value = Math.max(step.value, value)))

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
  step.value = 1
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
