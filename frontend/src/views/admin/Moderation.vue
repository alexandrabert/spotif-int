<!-- src/views/admin/Moderation.vue : page plein écran (les sous-pages glissent par-dessus depuis la droite) -->
<template>
  <div class="p-8 md:p-12 flex flex-col gap-10">
    <header class="flex items-center gap-4 mt-5">
      <BackButton fallback="/profil" />
      <div class="page-heading">
        <ShieldCheckIcon class="page-heading__icon page-heading__icon--gradient" />
        <h1 class="page-title page-title--section">Modération&nbsp;:</h1>
      </div>
    </header>
    <p v-if="saveStatusMessage" class="txt-s text-white bg-vert rounded-xl px-4 py-2 self-start" role="status">{{ saveStatusMessage }}</p>

    <!-- NOTIFICATIONS (rappels annuels : logos des listes, INTv...) -->
    <section v-if="notifications.length" aria-label="Notifications" class="flex flex-col gap-2">
      <div
        v-for="n in notifications"
        :key="n.id"
        class="flex items-start gap-3 bg-bleu/15 border border-bleu/40 rounded-[1.75rem] p-4"
      >
        <BellIcon class="w-5 h-5 text-bleu-clair shrink-0 mt-0.5" />
        <div class="flex-1 min-w-0">
          <p class="txt-m font-bold">{{ n.titre }}</p>
          <p class="txt-s text-gris-clair">{{ n.message }}</p>
        </div>
        <div class="flex flex-wrap justify-end gap-2 shrink-0">
          <button v-if="n.action_libelle" type="button" class="btn-primary" :disabled="busyNotification === n.id" @click="runNotificationAction(n)">
            {{ n.action_libelle }}
          </button>
          <button type="button" class="btn-secondary" :disabled="busyNotification === n.id" @click="markNotificationDone(n)">
            C'est fait
          </button>
        </div>
      </div>
    </section>

    <!-- CHIFFRES -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
      <div v-for="stat in stats" :key="stat.label" class="bg-surface px-6 py-4 rounded-[1.75rem]">
        <Skeletons v-if="loadingTracks" variant="texte" :count="1" />
        <span v-else class="txt-xl font-bold" :class="stat.color">{{ stat.value }}</span>
        <p class="txt-xs uppercase text-gris-clair font-bold mt-1">{{ stat.label }}</p>
      </div>
    </div>

    <!-- À VALIDER -->
    <section>
      <h2 class="page-title page-title--subsection mb-4">À valider ({{ pendingTracks.length }})&nbsp;:</h2>
      <Skeletons v-if="loadingTracks" variant="ligne" :count="2" />
      <EmptyState v-else-if="pendingTracks.length === 0" :icon="CheckIcon" title="Aucune musique en attente" />
      <TransitionGroup v-else name="row" tag="div" class="relative flex flex-col gap-3">
        <div v-for="track in pendingTracks" :key="track.id" class="bg-surface border border-orange/30 p-4 rounded-[1.75rem] flex flex-col gap-3">
          <MusiqueLigne :track="track">
            <template #subtitle>
              {{ getNomByOrgId(track.organisation_id) }} · proposée le {{ formatDate(track.date_creation) }}
            </template>
          </MusiqueLigne>
          <a v-if="track.lien_ext" :href="track.lien_ext" target="_blank" rel="noopener noreferrer" class="txt-xs text-bleu-clair hover:underline truncate">{{ track.lien_ext }}</a>
          <!-- Écoute avant validation (les liens YouTube seuls se vérifient via le lien) -->
          <audio v-if="track.audio_url" :src="mediaUrl(track.audio_url)" controls preload="none" class="w-full h-10"></audio>
          <div class="flex flex-wrap gap-2 justify-end">
            <button class="btn-ghost text-rouge mr-auto" :disabled="busyTrackId === track.id" @click="deleteTrack(track)">
              <Trash2Icon class="w-4 h-4" /> Supprimer
            </button>
            <button class="btn-secondary" @click="editTrack(track)">
              <EditIcon class="w-4 h-4" /> Modifier
            </button>
            <button class="btn-danger" :disabled="busyTrackId === track.id" @click="setTrackStatus(track, StatutMusique.REFUSEE)">
              <XIcon class="w-4 h-4" /> Refuser
            </button>
            <button class="btn-success" :disabled="busyTrackId === track.id" @click="setTrackStatus(track, StatutMusique.VALIDEE)">
              <CheckIcon class="w-4 h-4" /> Valider
            </button>
          </div>
        </div>
      </TransitionGroup>
    </section>

    <!-- SIGNALÉES PAR LES UTILISATEURS -->
    <section>
      <h2 class="page-title page-title--subsection mb-4">Signalés ({{ reported.length }})&nbsp;:</h2>
      <Skeletons v-if="loadingReported" variant="ligne" :count="1" />
      <EmptyState v-else-if="reported.length === 0" :icon="FlagIcon" title="Aucun signalement" />
      <TransitionGroup v-else name="row" tag="div" class="relative flex flex-col gap-3">
        <div v-for="item in reported" :key="item.musique.id" class="bg-surface border border-rouge/30 p-4 rounded-[1.75rem] flex flex-col gap-3">
          <MusiqueLigne :track="item.musique">
            <template #subtitle>
              {{ getNomByOrgId(item.musique.organisation_id) }} · {{ STATUS_TEXT[item.musique.status] ?? item.musique.status }}
            </template>
            <span class="inline-flex items-center gap-1 txt-xs font-bold px-2.5 py-1 rounded-xl bg-rouge/20 text-rouge">
              <FlagIcon class="w-3.5 h-3.5" /> {{ item.nb }}
            </span>
          </MusiqueLigne>
          <ul class="flex flex-col gap-1 txt-s">
            <li v-for="(s, i) in item.signalements" :key="i" class="text-white">
              <span class="font-bold">{{ s.libelle }}</span>
              <span v-if="s.commentaire" class="text-gris-clair"> : « {{ s.commentaire }} »</span>
              <span class="txt-xs text-gris-clair"> · {{ formatDate(s.date) }}</span>
            </li>
          </ul>
          <audio v-if="item.musique.audio_url" :src="mediaUrl(item.musique.audio_url)" controls preload="none" class="w-full h-10"></audio>
          <div class="flex flex-wrap gap-2 justify-end">
            <button class="btn-ghost text-rouge mr-auto" :disabled="busyTrackId === item.musique.id" @click="deleteTrack(item.musique)">
              <Trash2Icon class="w-4 h-4" /> Supprimer
            </button>
            <button class="btn-secondary" @click="editTrack(item.musique)">
              <EditIcon class="w-4 h-4" /> Modifier
            </button>
            <button class="btn-secondary" :disabled="busyTrackId === item.musique.id || item.musique.status === StatutMusique.MASQUEE" @click="hideReported(item.musique)">
              <EyeOffIcon class="w-4 h-4" /> Masquer
            </button>
            <button class="btn-success" :disabled="busyTrackId === item.musique.id" @click="dismissReports(item.musique)">
              <CheckIcon class="w-4 h-4" /> Rien à signaler
            </button>
          </div>
        </div>
      </TransitionGroup>
    </section>

    <!-- CATALOGUE COMPLET -->
    <section>
      <div class="flex items-center gap-2 mb-4">
        <h2 class="page-title page-title--subsection">Catalogue complet&nbsp;:</h2>
        <button type="button" class="btn-secondary ml-auto" @click="router.push('/moderation/catalogue')">
          <ListMusicIcon class="w-4 h-4" aria-hidden="true" /> Voir les musiques
        </button>
      </div>
      <Skeletons v-if="loadingTracks" variant="musique" :count="CATALOGUE_PREVIEW" />
      <EmptyState v-else-if="allTracks.length === 0" title="Aucune musique pour le moment" />
      
    </section>

    <!-- CLUBS & ASSOS (leurs listes, mandats et logos : sur leur page) -->
    <section>
      <div class="flex items-center gap-2 mb-4">
        <h2 class="page-title page-title--subsection">Clubs & Assos&nbsp;:</h2>
        <button v-if="!showOrgForm" class="btn-secondary ml-auto" @click="showOrgForm = true">
          <PlusIcon class="w-4 h-4" aria-hidden="true" /> Ajouter
        </button>
        <button
          class="btn-primary px-3"
          :class="showOrgForm ? 'ml-auto' : ''"
          :disabled="!hasOrganisationChanges"
          aria-label="Sauvegarder la visibilité"
          title="Sauvegarder"
          @click="saveOrganisationVisibility"
        >
          <SaveIcon class="w-5 h-5" aria-hidden="true" />
        </button>
      </div>
      <Transition name="step">
        <OrganisationForm
          v-if="showOrgForm"
          :organisations="allOrg"
          class="mb-4"
          @created="onOrganisationCreated"
          @cancel="showOrgForm = false"
        />
      </Transition>
      <Skeletons v-if="loadingOrgs" variant="carte" :count="8" />
      <div v-else class="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div v-for="org in structures" :key="org.id" class="flex flex-col gap-2 min-w-0">
          <!-- Même carré que la page Catégories : logo centré -->
          <div class="w-full aspect-square rounded-xl bg-surface flex items-center justify-center p-5 md:p-8 shadow-lg">
            <OrgLogo
              :src="org.logo"
              :alt="org.nom"
              class="w-full h-full object-contain transition-opacity"
              :class="org.status === STATUS_HIDDEN ? 'opacity-30' : ''"
            />
          </div>
          <div class="flex items-center gap-1 min-w-0">
            <span class="flex-1 font-bold txt-s truncate" :class="org.status === STATUS_HIDDEN ? 'text-gris-clair line-through' : 'text-white'">
              {{ org.nom }}
            </span>
            <button
              class="btn-icon p-1.5 text-blanc shrink-0"
              :aria-label="`Gérer ${org.nom} (logo, listes, mandats)`"
              @click="router.push(`/moderation/organisation/${org.id}`)"
            >
              <EditIcon class="w-5 h-5" />
            </button>
            <button
              class="btn-icon p-1.5 shrink-0"
              :class="org.status === STATUS_HIDDEN ? 'text-rouge' : 'text-blanc'"
              :aria-label="org.status === STATUS_HIDDEN ? `Afficher ${org.nom}` : `Masquer ${org.nom}`"
              :aria-pressed="org.status !== STATUS_HIDDEN"
              @click="toggleOrganisationVisibility(org.id)"
            >
              <EyeOffIcon v-if="org.status === STATUS_HIDDEN" class="w-5 h-5" />
              <EyeIcon v-else class="w-5 h-5" />
            </button>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onActivated, computed } from 'vue'
import { useRouter } from 'vue-router'
import { Bell as BellIcon, Plus as PlusIcon, Edit as EditIcon, Check as CheckIcon, X as XIcon, Trash2 as Trash2Icon, Flag as FlagIcon, Eye as EyeIcon, EyeOff as EyeOffIcon, Save as SaveIcon, ListMusic as ListMusicIcon, ShieldCheck as ShieldCheckIcon } from 'lucide-vue-next'
import MusiqueLigne from '@/components/MusiqueLigne.vue'
import BackButton from '@/components/ui/BackButton.vue'
import Skeletons from '@/components/ui/Skeletons.vue'
import EmptyState from '@/components/ui/EmptyState.vue'
import OrgLogo from '@/components/ui/OrgLogo.vue'
import OrganisationForm from '@/components/admin/OrganisationForm.vue'
import { flattenTree } from '@/utils/organisations'
import { STATUS_DOT, STATUS_TEXT } from '@/utils/moderation'
import { confirmDialog, errorDialog } from '@/utils/dialog'
import { apiErrorMessage } from '@/stores/playlists'
import { apiFetch, mediaUrl } from '@/utils/api'
import { StatutMusique, StatutOrganisation, TypeOrganisation, type Musique, type Organisation } from '@/types'

const router = useRouter()

const STATUS_PUBLIC = StatutOrganisation.PUBLIC
const STATUS_HIDDEN = StatutOrganisation.PRIVE

const allTracks = ref<Musique[]>([])
const allOrg = ref<Organisation[]>([])
const originalOrgStatus = ref<Record<number, string>>({})
const saveStatusMessage = ref('')
const loadingTracks = ref(true)
const loadingOrgs = ref(true)
const loadingReported = ref(true)

function editTrack(track: Musique) {
  router.push(`/moderation/edit/${track.id}`)
}

// 2. Fonction pour appeler ton API
async function fetchAllTracks() {
  try {
    // Note : On utilise l'URL de ton API (ajuste le port si besoin)
    const response = await apiFetch(`/sons/admin/all`)
    if (!response.ok) throw new Error('Erreur réseau')
    
    const data = await response.json()
    allTracks.value = data
  } catch (error) {
    console.error("Impossible de charger les musiques :", error)
  } finally {
    loadingTracks.value = false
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
  } catch (error) {
    console.error("Impossible de charger les organisations :", error)
  } finally {
    loadingOrgs.value = false
  }
}

onMounted(() => {
  fetchNotifications()
  fetchReported()
  fetchAllTracks()
  fetchAllOrg()
})

// Page gardée en mémoire (App.vue) : au retour d'une sous-page, on rafraîchit sans tout recharger,
// pour garder l'endroit où l'on était. Les changements de visibilité pas encore sauvegardés sont gardés.
let firstActivation = true
onActivated(() => {
  if (firstActivation) {
    firstActivation = false
    return
  }
  fetchReported()
  fetchAllTracks()
  if (!hasOrganisationChanges.value) fetchAllOrg()
})

// --- Notifications des admins ---
interface AdminNotification {
  id: number
  titre: string
  message: string
  action_libelle: string | null
}
const notifications = ref<AdminNotification[]>([])
const busyNotification = ref<number | null>(null)

async function fetchNotifications() {
  try {
    const res = await apiFetch('/notifications')
    if (res.ok) notifications.value = await res.json()
  } catch (error) {
    console.error('Impossible de charger les notifications :', error)
  }
}

async function notificationRequest(n: AdminNotification, path: 'traiter' | 'action') {
  busyNotification.value = n.id
  try {
    const res = await apiFetch(`/notifications/${n.id}/${path}`, { method: 'POST' })
    if (!res.ok) throw new Error(await apiErrorMessage(res))
    notifications.value = notifications.value.filter((x) => x.id !== n.id)
    return true
  } catch (error) {
    errorDialog((error as Error).message)
    return false
  } finally {
    busyNotification.value = null
  }
}

const markNotificationDone = (n: AdminNotification) => notificationRequest(n, 'traiter')

async function runNotificationAction(n: AdminNotification) {
  if (await notificationRequest(n, 'action')) {
    saveStatusMessage.value = `${n.action_libelle} : c'est fait.`
    fetchAllOrg()
  }
}

const stats = computed(() => [
  { label: 'En attente', value: tracksEnAttente.value, color: 'text-orange' },
  { label: 'Signalées', value: reported.value.length, color: 'text-rouge' },
  { label: 'Masquées', value: tracksCachee.value, color: 'text-gris-clair' },
  { label: 'Musiques', value: allTracks.value.length, color: 'text-white' },
])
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

async function fetchReported() {
  try {
    const res = await apiFetch('/sons/admin/signalements')
    if (!res.ok) throw new Error(`Erreur ${res.status}`)
    reported.value = await res.json()
  } catch (error) {
    console.error('Impossible de charger les signalements :', error)
  } finally {
    loadingReported.value = false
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
    errorDialog("L'opération a échoué, réessaie plus tard.")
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
  const ok = await confirmDialog({
    title: `Supprimer définitivement « ${track.titre} » ?`,
    message:
      'La musique et ses fichiers seront effacés, et elle disparaîtra des likes et des playlists. ' +
      'Pour la retirer temporairement, utilise plutôt « Masquer ».',
    confirmLabel: 'Supprimer',
    danger: true,
  })
  if (!ok) return
  busyTrackId.value = track.id
  try {
    const res = await apiFetch(`/sons/${track.id}`, { method: 'DELETE' })
    if (!res.ok && res.status !== 404) throw new Error(`Erreur ${res.status}`)
    allTracks.value = allTracks.value.filter((t) => t.id !== track.id)
    reported.value = reported.value.filter((r) => r.musique.id !== track.id)
    saveStatusMessage.value = `« ${track.titre} » a été supprimée.`
  } catch (error) {
    console.error(error)
    errorDialog('La suppression a échoué, réessaie plus tard.')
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
      [StatutMusique.REFUSEE]: 'a été refusée',
      [StatutMusique.MASQUEE]: 'est masquée',
    }
    saveStatusMessage.value = `« ${track.titre} » ${STATUS_MESSAGES[status] ?? 'a été mise à jour'}.`
  } catch (error) {
    console.error(error)
    errorDialog('La mise à jour du statut a échoué, réessaie.')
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

// --- Ajout d'organisations et logos ---
const showOrgForm = ref(false)
// Seulement les assos et les clubs : leurs logos, listes, mandats et crews sont sur leur page
const structures = computed(() =>
  flattenTree(allOrg.value)
    .map(({ org }) => org)
    .filter((org) => org.type === TypeOrganisation.ASSOCIATION || org.type === TypeOrganisation.CLUB),
)

// Catalogue : les 5 derniers ajouts ; « Voir les musiques » ouvre le catalogue complet
const CATALOGUE_PREVIEW = 5
const visibleCatalogue = computed(() =>
  [...allTracks.value].sort((a, b) => b.date_creation.localeCompare(a.date_creation)).slice(0, CATALOGUE_PREVIEW),
)

function onOrganisationCreated(org: Organisation) {
  allOrg.value.push(org)
  originalOrgStatus.value[org.id] = org.status
  showOrgForm.value = false
  saveStatusMessage.value = `« ${org.nom} » ajoutée`
  setTimeout(() => (saveStatusMessage.value = ''), 3000)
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

