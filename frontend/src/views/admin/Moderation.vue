<!-- src/views/admin/Moderation.vue -->
<template>
  <div class="p-8 pb-24 md:m-5">
    <header class="page-heading mb-8 flex items-center gap-4">
      <ShieldCheckIcon class="page-heading__icon page-heading__icon--lg page-heading__icon--gradient" />
      <h1 class="page-title page-title--section">Modération</h1>
    </header>
    <p v-if="saveStatusMessage" class="mb-6 text-sm text-green-300">{{ saveStatusMessage }}</p>

    <!-- SECTION 1 : DASHBOARD (Statistiques) -->
    <div class="grid grid-cols-3 gap-4 mb-8">
      <div class="bg-[#1e1e1e] p-4 rounded-xl border border-orange-500/30">
        <span class="text-3xl font-bold text-orange-400">{{ tracksEnAttente }}</span>
        <p class="text-[10px] uppercase text-gray-400 font-bold mt-1">En attente</p>
      </div>
      <div class="bg-[#1e1e1e] p-4 rounded-xl border border-gray-500">
        <span class="text-3xl font-bold text-gray-500">{{ tracksCachee }}</span>
        <p class="text-[10px] uppercase text-gray-500 font-bold mt-1">Masquées</p>
      </div>
      <div class="bg-[#1e1e1e] p-4 rounded-xl border border-gray-100">
        <span class="text-3xl font-bold text-white">{{ allTracks.length }}</span>
        <p class="text-[10px] uppercase text-gray-200 font-bold mt-1">Total Musiques</p>
      </div>
    </div>

    <!-- SECTION 2 : SONS À VALIDER -->
    <section class="mb-10">
      <div class="page-card-div">
        <h2 class="page-card-title">À valider ({{ pendingTracks.length }})</h2>
      </div>
      <p v-if="pendingTracks.length === 0" class="text-sm text-gray-500">Aucun son en attente 🎉</p>
      <div class="flex flex-col gap-3">
        <div v-for="track in pendingTracks" :key="track.id" class="bg-[#1e1e1e] border border-orange-500/20 p-4 rounded-xl flex flex-col gap-3">
          <div class="flex items-start gap-4">
            <img v-if="track.cover" :src="mediaUrl(track.cover)" alt="" class="w-14 h-14 rounded-lg object-cover shrink-0" />
            <div class="flex flex-col min-w-0 flex-1">
              <span class="font-bold truncate">{{ track.titre }}</span>
              <span class="text-sm text-gray-500">Par {{ getNomByOrgId(track.organisation_id) }} · proposé le {{ formatDate(track.date_creation) }}</span>
              <a v-if="track.lien_ext" :href="track.lien_ext" target="_blank" rel="noopener noreferrer"
                 class="text-xs text-blue-400 hover:underline truncate">{{ track.lien_ext }}</a>
            </div>
          </div>
          <!-- Écoute avant validation (les liens YouTube seuls se vérifient via le lien) -->
          <audio v-if="track.audio_url" :src="mediaUrl(track.audio_url)" controls preload="none" class="w-full h-10"></audio>
          <div class="flex flex-wrap gap-2 justify-end">
            <button @click="router.push(`/moderation/edit/${track.id}`)"
              class="inline-flex items-center gap-1.5 bg-[#2a2a2a] hover:bg-[#333] px-3 py-2 rounded-lg text-sm text-blue-400">
              <EditIcon class="w-4 h-4" /> Modifier
            </button>
            <button @click="deleteTrack(track)" :disabled="busyTrackId === track.id"
              class="inline-flex items-center gap-1.5 hover:bg-red-500/10 px-3 py-2 rounded-lg text-sm text-red-400/80 disabled:opacity-50 mr-auto">
              <Trash2Icon class="w-4 h-4" /> Supprimer
            </button>
            <button @click="setTrackStatus(track, StatutMusique.REFUSEE)" :disabled="busyTrackId === track.id"
              class="inline-flex items-center gap-1.5 bg-red-500/10 hover:bg-red-500/20 px-3 py-2 rounded-lg text-sm font-bold text-red-400 disabled:opacity-50">
              <XIcon class="w-4 h-4" /> Refuser
            </button>
            <button @click="setTrackStatus(track, StatutMusique.VALIDEE)" :disabled="busyTrackId === track.id"
              class="inline-flex items-center gap-1.5 bg-green-500/15 hover:bg-green-500/25 px-3 py-2 rounded-lg text-sm font-bold text-green-400 disabled:opacity-50">
              <CheckIcon class="w-4 h-4" /> Valider
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- SECTION 2 bis : SONS SIGNALÉS PAR LES UTILISATEURS -->
    <section class="mb-10">
      <div class="page-card-div">
        <h2 class="page-card-title">Signalés ({{ reported.length }})</h2>
      </div>
      <p v-if="reported.length === 0" class="text-sm text-gray-500">Aucun signalement</p>
      <TransitionGroup name="row" tag="div" class="relative flex flex-col gap-3">
        <div v-for="item in reported" :key="item.musique.id" class="bg-[#1e1e1e] border border-red-500/20 p-4 rounded-xl flex flex-col gap-3">
          <div class="flex items-start gap-4">
            <img v-if="item.musique.cover" :src="mediaUrl(item.musique.cover)" alt="" class="w-14 h-14 rounded-lg object-cover shrink-0" />
            <div class="flex flex-col min-w-0 flex-1">
              <span class="font-bold truncate">{{ item.musique.titre }}</span>
              <span class="text-sm text-gray-500">Par {{ getNomByOrgId(item.musique.organisation_id) }} · {{ STATUS_TEXT[item.musique.status] ?? item.musique.status }}</span>
            </div>
            <span class="shrink-0 inline-flex items-center gap-1 text-xs font-bold px-2.5 py-1 rounded-full bg-red-500/15 text-red-400">
              <FlagIcon class="w-3.5 h-3.5" /> {{ item.nb }}
            </span>
          </div>
          <ul class="flex flex-col gap-1 text-sm">
            <li v-for="(s, i) in item.signalements" :key="i" class="text-gray-300">
              <span class="font-semibold">{{ s.libelle }}</span>
              <span v-if="s.commentaire" class="text-gray-400"> : « {{ s.commentaire }} »</span>
              <span class="text-xs text-gray-600"> · {{ formatDate(s.date) }}</span>
            </li>
          </ul>
          <audio v-if="item.musique.audio_url" :src="mediaUrl(item.musique.audio_url)" controls preload="none" class="w-full h-10"></audio>
          <div class="flex flex-wrap gap-2 justify-end">
            <button @click="deleteTrack(item.musique)" :disabled="busyTrackId === item.musique.id"
              class="inline-flex items-center gap-1.5 hover:bg-red-500/10 px-3 py-2 rounded-lg text-sm text-red-400/80 disabled:opacity-50 mr-auto">
              <Trash2Icon class="w-4 h-4" /> Supprimer
            </button>
            <button @click="router.push(`/moderation/edit/${item.musique.id}`)"
              class="inline-flex items-center gap-1.5 bg-[#2a2a2a] hover:bg-[#333] px-3 py-2 rounded-lg text-sm text-blue-400">
              <EditIcon class="w-4 h-4" /> Modifier
            </button>
            <button @click="hideReported(item.musique)" :disabled="busyTrackId === item.musique.id || item.musique.status === StatutMusique.MASQUEE"
              class="inline-flex items-center gap-1.5 bg-[#2a2a2a] hover:bg-[#333] px-3 py-2 rounded-lg text-sm text-gray-300 disabled:opacity-50">
              <EyeOffIcon class="w-4 h-4" /> Masquer
            </button>
            <button @click="dismissReports(item.musique)" :disabled="busyTrackId === item.musique.id"
              class="inline-flex items-center gap-1.5 bg-green-500/15 hover:bg-green-500/25 px-3 py-2 rounded-lg text-sm font-bold text-green-400 disabled:opacity-50">
              <CheckIcon class="w-4 h-4" /> Rien à signaler
            </button>
          </div>
        </div>
      </TransitionGroup>
    </section>

    <!-- SECTION 2 ter : SONS EN VEDETTE (ajout depuis la fiche d'un son) -->
    <section class="mb-10">
      <div class="page-card-div">
        <h2 class="page-card-title">En vedette ({{ featured.length }})</h2>
      </div>
      <p v-if="featured.length === 0" class="text-sm text-gray-500">
        Aucun son en vedette. Ouvre un son du catalogue pour l'y mettre.
      </p>
      <TransitionGroup name="row" tag="div" class="relative flex flex-col gap-2">
        <div v-for="track in featured" :key="track.id" class="flex items-center gap-3 bg-[#1e1e1e] border border-yellow-500/20 px-4 py-3 rounded-lg">
          <img v-if="track.cover" :src="mediaUrl(track.cover)" alt="" class="w-10 h-10 rounded-md object-cover shrink-0" />
          <div class="flex flex-col min-w-0 flex-1">
            <span class="font-bold truncate">{{ track.titre }}</span>
            <span class="text-sm text-gray-500 truncate">
              Par {{ getNomByOrgId(track.organisation_id) }}
              <template v-if="track.status !== StatutMusique.VALIDEE"> · {{ STATUS_TEXT[track.status] ?? track.status }} (non affiché)</template>
            </span>
          </div>
          <button @click="removeFeatured(track)" :disabled="busyTrackId === track.id"
            class="shrink-0 inline-flex items-center gap-1.5 bg-[#2a2a2a] hover:bg-yellow-500/15 px-3 py-2 rounded-lg text-sm text-yellow-400 disabled:opacity-50"
            :aria-label="`Retirer ${track.titre} des vedettes`">
            <StarOffIcon class="w-4 h-4" /> Retirer
          </button>
        </div>
      </TransitionGroup>
    </section>

    <!-- SECTION 3 : TOUTES LES MUSIQUES -->
    <section class="mb-10">
      <div class="page-card-div">
        <h2 class="page-card-title">Catalogue complet</h2>
      </div>
      <div class="flex flex-col gap-2">
        <TransitionGroup name="row" tag="div" class="relative flex flex-col gap-2">
        <div v-for="track in allTracks" :key="track.id" class="flex items-center justify-between bg-[#1e1e1e] px-5 p-3 rounded-lg">
          
          <div class="flex flex-col truncate flex-1 pr-2">
            <div class="flex items-center gap-2">
              <div 
                class="w-2 h-2 rounded-full"
                :class="track.status === 'validee' ? 'bg-green-500' : track.status === 'en_attente' ? 'bg-orange-500' : 'bg-red-500'"
              ></div>
              <span class="font-bold text-m truncate">{{ track.titre }}</span>
              <!-- Pastille de statut -->
            </div>
            <span class="text-s text-gray-500">Par {{ getNomByOrgId(track.organisation_id) }}</span>
          </div>

          <div class="flex items-center gap-2 shrink-0">
            <button 
              @click="router.push(`/moderation/edit/${track.id}`)"
              class="bg-[#2a2a2a] p-1.5 rounded-lg text-blue-400 hover:bg-[#333]"
              :aria-label="`Modifier ${track.titre}`"
            >
              <EditIcon class="w-[21px] h-[21px]" />
            </button>
          </div>
        </div>
        </TransitionGroup>
      </div>
    </section>

    <!-- SECTION 4 : ORGANISATIONS (Clubs/Assos) -->
    <section class="mb-10">
      <div class="page-card-div flex flex-space-between align-items-center gap-4 mb-4">
        <h2 class="page-card-title">Clubs & Assos</h2>
        <button
          @click="saveOrganisationVisibility"
          :disabled="!hasOrganisationChanges"
          class="ml-auto rounded-full bg-gradient-to-r from-[#2566EB] to-[#22CBEE] px-4 text-sm font-semibold text-white shadow-lg shadow-[#2566EB]/20 transition hover:brightness-110 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          Sauvegarder
        </button>
      </div>
      <div class="flex flex-col gap-2">
        <div v-for="org in allOrg" :key="org.id" class="flex items-center justify-between bg-[#1e1e1e] p-3 rounded-lg">
          <div class="flex items-center gap-3">
            <img :src="org.logo ?? ''" class="w-15 h-15 object-contain" :class="org.status === STATUS_HIDDEN ? 'opacity-50' : ''" />
            <span class="font-bold text-m" :class="org.status === STATUS_HIDDEN ? 'text-gray-500 line-through' : 'text-white'">{{ org.nom }}</span>
          </div>
          <!-- Bouton Masquer/Afficher -->
          <button 
            @click="toggleOrganisationVisibility(org.id)"
            class="text-s font-bold px-3 py-1.5 rounded"
            :class="org.status === STATUS_HIDDEN ? 'bg-red-500/10 text-red-500' : 'bg-green-500/10 text-green-500'">
            {{ org.status === STATUS_HIDDEN ? 'Masquée' : 'Affichée' }}
          </button>
        </div>
      </div>
    </section>

  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ShieldCheck as ShieldCheckIcon, Edit as EditIcon, Check as CheckIcon, X as XIcon, Trash2 as Trash2Icon, Flag as FlagIcon, EyeOff as EyeOffIcon, StarOff as StarOffIcon } from 'lucide-vue-next'
import { apiFetch, mediaUrl } from '@/utils/api'
import { StatutMusique, StatutOrganisation, type Musique, type Organisation } from '@/types'

const router = useRouter()

const STATUS_PUBLIC = StatutOrganisation.PUBLIC
const STATUS_HIDDEN = StatutOrganisation.PRIVE

const allTracks = ref<Musique[]>([])
const allOrg = ref<Organisation[]>([])
const originalOrgStatus = ref<Record<number, string>>({})
const saveStatusMessage = ref('')

// 2. Fonction pour appeler ton API
async function fetchAllTracks() {
  try {
    // Note : On utilise l'URL de ton API (ajuste le port si besoin)
    const response = await apiFetch(`/sons/admin/all`)
    if (!response.ok) throw new Error('Erreur réseau')
    
    const data = await response.json()
    allTracks.value = data // On remplit notre variable
    console.log("Toutes les musiques chargées :", allTracks.value)
  } catch (error) {
    console.error("Impossible de charger les musiques :", error)
  }
}

// 2. Fonction pour appeler ton API
async function fetchAllOrg() {
  try {
    // Note : On utilise l'URL de ton API (ajuste le port si besoin)
    const response = await apiFetch(`/organisations/all-org`)
    if (!response.ok) throw new Error('Erreur réseau')
    
    const data = await response.json()
    allOrg.value = data // On remplit notre variable
    originalOrgStatus.value = Object.fromEntries(data.map((org: any) => [org.id, org.status]))
    console.log("Toutes les organisations chargées :", allOrg.value)
  } catch (error) {
    console.error("Impossible de charger les organisations :", error)
  }
}

onMounted(async () => {
  fetchReported()
  fetchFeatured()
  await fetchAllTracks()
  await fetchAllOrg()
})
// Les plus anciennes propositions d'abord (file d'attente)
const pendingTracks = computed(() =>
  allTracks.value
    .filter((t) => t.status === StatutMusique.EN_ATTENTE)
    .sort((a, b) => String(a.date_creation).localeCompare(String(b.date_creation))),
)
const busyTrackId = ref<number | null>(null)

function formatDate(value: string | Date | null | undefined) {
  return value ? new Date(value).toLocaleDateString('fr-FR') : ''
}

// --- Signalements ---
interface SonSignale {
  musique: Musique
  nb: number
  signalements: { motif: string; libelle: string; commentaire: string | null; date: string }[]
}
const reported = ref<SonSignale[]>([])
const STATUS_TEXT: Record<string, string> = {
  [StatutMusique.VALIDEE]: 'en ligne',
  [StatutMusique.MASQUEE]: 'masqué',
  [StatutMusique.EN_ATTENTE]: 'en attente',
  [StatutMusique.REFUSEE]: 'refusé',
}

async function fetchReported() {
  try {
    const res = await apiFetch('/sons/admin/signalements')
    if (!res.ok) throw new Error(`Erreur ${res.status}`)
    reported.value = await res.json()
  } catch (error) {
    console.error('Impossible de charger les signalements :', error)
  }
}

// --- Vedettes ---
const featured = ref<Musique[]>([])

async function fetchFeatured() {
  try {
    const res = await apiFetch('/sons/admin/vedettes')
    if (!res.ok) throw new Error(`Erreur ${res.status}`)
    featured.value = await res.json()
  } catch (error) {
    console.error('Impossible de charger les vedettes :', error)
  }
}

// Un clic, sans confirmation : on peut la remettre depuis la fiche du son
async function removeFeatured(track: Musique) {
  busyTrackId.value = track.id
  try {
    const res = await apiFetch(`/sons/${track.id}/vedette`, { method: 'DELETE' })
    if (!res.ok) throw new Error(`Erreur ${res.status}`)
    featured.value = featured.value.filter((t) => t.id !== track.id)
    saveStatusMessage.value = `« ${track.titre} » n'est plus en vedette.`
  } catch (error) {
    console.error(error)
    alert("L'opération a échoué, réessaie plus tard.")
  } finally {
    busyTrackId.value = null
  }
}

async function dismissReports(track: Musique) {
  busyTrackId.value = track.id
  try {
    const res = await apiFetch(`/sons/${track.id}/signalements`, { method: 'DELETE' })
    if (!res.ok) throw new Error(`Erreur ${res.status}`)
    reported.value = reported.value.filter((r) => r.musique.id !== track.id)
    saveStatusMessage.value = `Signalements de « ${track.titre} » classés.`
  } catch (error) {
    console.error(error)
    alert("L'opération a échoué, réessaie plus tard.")
  } finally {
    busyTrackId.value = null
  }
}

async function hideReported(track: Musique) {
  await setTrackStatus(track, StatutMusique.MASQUEE)
  const inCatalogue = allTracks.value.find((t) => t.id === track.id)
  if (inCatalogue) inCatalogue.status = StatutMusique.MASQUEE
}

async function deleteTrack(track: Musique) {
  const ok = confirm(
    `Supprimer définitivement « ${track.titre} » ?\n\n` +
      'Le son et ses fichiers seront effacés, et il disparaîtra des likes et playlists. ' +
      'Pour le retirer temporairement, utilise plutôt le statut « Masqué ».',
  )
  if (!ok) return
  busyTrackId.value = track.id
  try {
    const res = await apiFetch(`/sons/${track.id}`, { method: 'DELETE' })
    if (!res.ok && res.status !== 404) throw new Error(`Erreur ${res.status}`)
    allTracks.value = allTracks.value.filter((t) => t.id !== track.id)
    reported.value = reported.value.filter((r) => r.musique.id !== track.id)
    featured.value = featured.value.filter((t) => t.id !== track.id)
    saveStatusMessage.value = `« ${track.titre} » a été supprimé.`
  } catch (error) {
    console.error(error)
    alert('La suppression a échoué, réessaie plus tard.')
  } finally {
    busyTrackId.value = null
  }
}

async function setTrackStatus(track: Musique, status: StatutMusique) {
  busyTrackId.value = track.id
  try {
    const form = new FormData()
    form.append('status', status)
    const res = await apiFetch(`/sons/${track.id}`, { method: 'PATCH', body: form })
    if (!res.ok) throw new Error(`Erreur ${res.status}`)
    track.status = status
    const STATUS_MESSAGES: Partial<Record<StatutMusique, string>> = {
      [StatutMusique.VALIDEE]: 'est en ligne',
      [StatutMusique.REFUSEE]: 'a été refusé',
      [StatutMusique.MASQUEE]: 'est masqué',
    }
    saveStatusMessage.value = `« ${track.titre} » ${STATUS_MESSAGES[status] ?? 'a été mis à jour'}.`
  } catch (error) {
    console.error(error)
    alert('La mise à jour du statut a échoué, réessaie.')
  } finally {
    busyTrackId.value = null
  }
}

const tracksEnAttente = computed(() =>
  allTracks.value.filter((t) => t.status === StatutMusique.EN_ATTENTE).length
)
const tracksCachee = computed(() =>
  allTracks.value.filter((t) => t.status === StatutMusique.MASQUEE).length
)
const hasOrganisationChanges = computed(() =>
  allOrg.value.some((org: any) => originalOrgStatus.value[org.id] !== org.status)
)

async function saveOrganisationVisibility() {
  saveStatusMessage.value = ''
  const changes = allOrg.value.filter((org: any) => originalOrgStatus.value[org.id] !== org.status)

  if (!changes.length) {
    saveStatusMessage.value = 'Aucune modification à enregistrer.'
    return
  }

  try {
    await Promise.all(changes.map(async (org: any) => {
      const response = await apiFetch(`/organisations/${org.id}`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ status: org.status })
      })
      if (!response.ok) {
        const errorText = await response.text()
        throw new Error(`Échec sauvegarde organisation ${org.nom} : ${errorText}`)
      }
    }))

    originalOrgStatus.value = Object.fromEntries(allOrg.value.map((org: any) => [org.id, org.status]))
    saveStatusMessage.value = 'Modifications enregistrées en base de données.'
  } catch (error) {
    console.error(error)
    saveStatusMessage.value = 'Erreur lors de l’enregistrement. Vérifiez la console.'
  }
}

function getNomByOrgId(orgId: number) {
  const org = allOrg.value.find((o: any) => o.id === orgId)
  return org ? org.nom : "Inconnu"
}

function toggleOrganisationVisibility(orgId: number) {
  const org = allOrg.value.find((o: any) => o.id === orgId)
  if (!org) return

  org.status = org.status === STATUS_HIDDEN ? STATUS_PUBLIC : STATUS_HIDDEN
}

</script>

<style scoped>
/* Son supprimé : la ligne s'efface et les suivantes remontent en douceur */
.row-move { transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1); }
.row-leave-active { transition: opacity 0.25s ease, transform 0.25s ease; position: absolute; width: 100%; }
.row-leave-to { opacity: 0; transform: translateX(-24px); }
</style>

