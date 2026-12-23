<!--
  Page admin d'une asso ou d'un club : ses listes de campagne (choisir laquelle est devenue
  le mandat), ses mandats / crews, et l'ajout des nouveaux chaque année.
-->
<template>
  <div class="p-8 md:p-12">
    <header class="flex items-center gap-4 my-5">
      <BackButton fallback="/moderation" />
      <div v-if="!org" class="skeleton h-8 w-2/3" />
      <h1 v-else class="page-title page-title--section truncate">{{ org.nom }}</h1>
    </header>

    <Skeletons v-if="loading" variant="ligne" :count="4" />
    <EmptyState v-else-if="!org" title="Organisation introuvable" />

    <div v-else class="flex flex-col gap-8 max-w-3xl">
      <!-- L'asso / le club -->
      <section class="flex items-center gap-4 bg-surface p-4 rounded-[1.75rem]">
        <OrgLogoButton :org="org" :editable="hasOwnLogo(org, all)" :busy="busyId === org.id" @pick="pickLogoFor(org)" />
        <div class="flex flex-col gap-1 min-w-0">
          <span class="font-bold txt-l truncate">{{ org.nom }}</span>
          <span class="txt-s text-gris-clair truncate">{{ parentName ? `${TYPE_LABELS[org.type]} · ${parentName}` : TYPE_LABELS[org.type] }}</span>
        </div>
        <VisibilityButton :org="org" :busy="busyId === org.id" class="ml-auto" @toggle="toggleVisibility(org)" />
      </section>

      <!-- Listes de campagne : l'admin choisit laquelle est devenue le mandat -->
      <section v-if="listes.length">
        <h2 class="page-title page-title--subsection mb-1">Listes de campagne&nbsp;:</h2>
        <p class="txt-s text-gris-clair mb-4">Après l'élection, choisis la liste qui devient le mandat de l'année.</p>
        <div class="flex flex-col gap-2">
          <div v-for="liste in listes" :key="liste.id" class="flex items-center gap-3 bg-surface p-3 px-4 rounded-[1.5rem]">
            <OrgLogoButton :org="liste" :editable="true" :busy="busyId === liste.id" @pick="pickLogoFor(liste)" />
            <span class="font-bold txt-m truncate" :class="hiddenClass(liste)">{{ liste.nom }}</span>
            <button class="btn-primary shrink-0 ml-auto" :disabled="busyId === liste.id" @click="elireListe(liste)">
              Devient le mandat
            </button>
            <VisibilityButton :org="liste" :busy="busyId === liste.id" @toggle="toggleVisibility(liste)" />
          </div>
        </div>
      </section>

      <!-- Mandats (ou crews) : un par année, le plus récent d'abord -->
      <section>
        <div class="flex items-center gap-3 mb-4">
          <h2 class="page-title page-title--subsection">{{ mandatTitle }}&nbsp;:</h2>
          <button v-if="!showForm" class="btn-secondary ml-auto" @click="showForm = true">
            <PlusIcon class="w-4 h-4" aria-hidden="true" /> Ajouter
          </button>
        </div>
        <Transition name="step">
          <OrganisationForm
            v-if="showForm"
            :organisations="all"
            :parent="org"
            class="mb-4"
            @created="onCreated"
            @cancel="showForm = false"
          />
        </Transition>
        <EmptyState v-if="mandats.length === 0 && !showForm" :title="`Aucun ${mandatTitle.toLowerCase().replace(/s$/, '')} pour le moment`" />
        <div v-else class="flex flex-col gap-2">
          <div v-for="mandat in mandats" :key="mandat.id" class="flex items-center gap-3 bg-surface p-3 px-4 rounded-[1.5rem]">
            <OrgLogoButton :org="mandat" :editable="hasOwnLogo(mandat, all)" :busy="busyId === mandat.id" @pick="pickLogoFor(mandat)" />
            <span class="font-bold txt-m truncate" :class="hiddenClass(mandat)">{{ mandat.nom }}</span>
            <OrganisationTags :organisation="mandat" />
            <VisibilityButton :org="mandat" :busy="busyId === mandat.id" class="ml-auto" @toggle="toggleVisibility(mandat)" />
          </div>
        </div>
      </section>

      <input ref="logoInput" type="file" :accept="LOGO_ACCEPT" class="hidden" @change="onLogoFile" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, defineComponent, h, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { Edit as EditIcon, Plus as PlusIcon } from 'lucide-vue-next'
import BackButton from '@/components/ui/BackButton.vue'
import Skeletons from '@/components/ui/Skeletons.vue'
import EmptyState from '@/components/ui/EmptyState.vue'
import OrgLogo from '@/components/ui/OrgLogo.vue'
import OrganisationTags from '@/components/OrganisationTags.vue'
import OrganisationForm from '@/components/admin/OrganisationForm.vue'
import { StatutOrganisation, TypeOrganisation, type Organisation } from '@/types'
import { TYPE_LABELS, compareSiblings } from '@/utils/organisations'
import { LOGO_ACCEPT, elire, hasOwnLogo, loadAllOrganisations, setStatus, uploadLogo } from '@/utils/adminOrganisations'
import { confirmDialog, errorDialog } from '@/utils/dialog'

const route = useRoute()
const all = ref<Organisation[]>([])
const loading = ref(true)
const busyId = ref<number | null>(null)
const showForm = ref(false)

const orgId = computed(() => Number(route.params.id))
const org = computed(() => all.value.find((o) => o.id === orgId.value) ?? null)
const parentName = computed(() => all.value.find((o) => o.id === org.value?.parent_id)?.nom ?? '')
const children = computed(() => all.value.filter((o) => o.parent_id === orgId.value).sort(compareSiblings))
const listes = computed(() => children.value.filter((o) => o.type === TypeOrganisation.LISTE))
const mandats = computed(() =>
  children.value.filter((o) => o.type === TypeOrganisation.MANDAT || o.type === TypeOrganisation.CREW),
)
const mandatTitle = computed(() =>
  org.value?.type === TypeOrganisation.CLUB && mandats.value.some((m) => m.type === TypeOrganisation.CREW) ? 'Crews' : 'Mandats',
)

onMounted(async () => {
  try {
    all.value = await loadAllOrganisations()
  } catch (error) {
    errorDialog((error as Error).message)
  } finally {
    loading.value = false
  }
})

const hiddenClass = (o: Organisation) => (o.status === StatutOrganisation.PRIVE ? 'text-gris-clair line-through' : 'text-white')

async function run(target: Organisation, action: () => Promise<void>) {
  busyId.value = target.id
  try {
    await action()
  } catch (error) {
    errorDialog((error as Error).message)
  } finally {
    busyId.value = null
  }
}

function toggleVisibility(target: Organisation) {
  const next = target.status === StatutOrganisation.PRIVE ? StatutOrganisation.PUBLIC : StatutOrganisation.PRIVE
  run(target, () => setStatus(target, next))
}

async function elireListe(liste: Organisation) {
  const others = listes.value.filter((l) => l.id !== liste.id).map((l) => l.nom)
  const ok = await confirmDialog({
    title: `« ${liste.nom} » devient le mandat ?`,
    message:
      `Elle garde son nom, son logo et ses musiques.` +
      (others.length ? ` ${others.join(', ')} reste${others.length > 1 ? 'nt' : ''} une liste de campagne.` : ''),
    confirmLabel: 'Confirmer',
  })
  if (ok) run(liste, () => elire(liste))
}

function onCreated(created: Organisation) {
  all.value.push(created)
  showForm.value = false
}

// --- Logos ---
const logoInput = ref<HTMLInputElement | null>(null)
const logoTarget = ref<Organisation | null>(null)
function pickLogoFor(target: Organisation) {
  logoTarget.value = target
  logoInput.value?.click()
}
function onLogoFile(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  const target = logoTarget.value
  input.value = ''
  if (file && target) run(target, async () => void (target.logo = await uploadLogo(target, file)))
}

// --- Petits composants de ligne ---
const OrgLogoButton = defineComponent({
  props: { org: { type: Object as () => Organisation, required: true }, editable: Boolean, busy: Boolean },
  emits: ['pick'],
  setup(props, { emit }) {
    return () => {
      const logo = h(OrgLogo, {
        src: props.org.logo,
        class: ['w-12 h-12 object-contain', props.org.status === StatutOrganisation.PRIVE ? 'opacity-50' : ''],
      })
      if (!props.editable) return h('span', { class: 'w-12 h-12 shrink-0 flex items-center justify-center' }, [logo])
      return h(
        'button',
        {
          type: 'button',
          class: 'relative shrink-0 rounded-xl',
          'aria-label': `Changer le logo de ${props.org.nom}`,
          disabled: props.busy,
          onClick: () => emit('pick'),
        },
        [logo, h('span', { class: 'absolute -bottom-1 -right-1 bg-gris-fonce rounded-full p-1' }, [h(EditIcon, { class: 'w-3 h-3', 'aria-hidden': 'true' })])],
      )
    }
  },
})

const VisibilityButton = defineComponent({
  props: { org: { type: Object as () => Organisation, required: true }, busy: Boolean },
  emits: ['toggle'],
  setup(props, { emit }) {
    return () => {
      const hidden = props.org.status === StatutOrganisation.PRIVE
      return h(
        'button',
        {
          class: ['btn shrink-0', hidden ? 'bg-rouge/20 text-rouge' : 'bg-vert text-white'],
          disabled: props.busy,
          onClick: () => emit('toggle'),
        },
        hidden ? 'Masquée' : 'Affichée',
      )
    }
  },
})
</script>
