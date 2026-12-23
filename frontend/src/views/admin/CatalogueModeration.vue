<!-- Catalogue complet de la modération : toutes les musiques (tous statuts), les plus récentes d'abord -->
<template>
  <div class="p-8 md:p-12">
    <header class="flex items-center gap-4 my-5">
      <BackButton fallback="/moderation" />
      <h1 class="page-title page-title--section truncate">Catalogue complet&nbsp;:</h1>
    </header>

    <div class="flex flex-col gap-4 max-w-3xl">
      <input
        v-model="query"
        type="search"
        class="field"
        placeholder="Chercher un titre ou une organisation"
        aria-label="Chercher dans le catalogue"
      />
      <p v-if="!loading" class="txt-s text-gris-clair">
        {{ filtered.length }} musique{{ filtered.length > 1 ? 's' : '' }}
      </p>

      <Skeletons v-if="loading" variant="musique" :count="8" />
      <EmptyState v-else-if="filtered.length === 0" :title="query ? 'Aucune musique ne correspond' : 'Aucune musique pour le moment'" />
      <div v-else class="flex flex-col gap-4">
        <div v-for="track in filtered" :key="track.id" class="bg-surface p-3 rounded-[1.5rem]">
          <MusiqueLigne :track="track" compact>
            <template #subtitle>
              <span class="inline-block w-2 h-2 rounded-full mr-1.5 align-middle" :class="STATUS_DOT[track.status] ?? 'bg-gris'" :title="STATUS_TEXT[track.status]" />
              {{ orgName(track.organisation_id) }}
            </template>
            <button class="btn-icon p-1.5 text-blanc" :aria-label="`Modifier ${track.titre}`" @click="router.push(`/moderation/edit/${track.id}`)">
              <EditIcon class="w-[21px] h-[21px]" />
            </button>
          </MusiqueLigne>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onActivated, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Edit as EditIcon } from 'lucide-vue-next'
import BackButton from '@/components/ui/BackButton.vue'
import Skeletons from '@/components/ui/Skeletons.vue'
import EmptyState from '@/components/ui/EmptyState.vue'
import MusiqueLigne from '@/components/MusiqueLigne.vue'
import type { Musique, Organisation } from '@/types'
import { apiFetch } from '@/utils/api'
import { normalize } from '@/utils/organisations'
import { loadAllOrganisations } from '@/utils/adminOrganisations'
import { STATUS_DOT, STATUS_TEXT } from '@/utils/moderation'

const router = useRouter()
const tracks = ref<Musique[]>([])
const orgs = ref<Organisation[]>([])
const loading = ref(true)
const query = ref('')

const orgName = (id: number) => orgs.value.find((o) => o.id === id)?.nom ?? 'Inconnu'

const sorted = computed(() => [...tracks.value].sort((a, b) => b.date_creation.localeCompare(a.date_creation)))
// Tous les mots tapés doivent apparaître dans le titre ou le nom de l'organisation
const filtered = computed(() => {
  const words = normalize(query.value).split(/\s+/).filter(Boolean)
  if (!words.length) return sorted.value
  return sorted.value.filter((track) => {
    const text = normalize(`${track.titre} ${orgName(track.organisation_id)}`)
    return words.every((word) => text.includes(word))
  })
})

async function load() {
  try {
    const [res, all] = await Promise.all([apiFetch('/sons/admin/all'), loadAllOrganisations()])
    if (res.ok) tracks.value = await res.json()
    orgs.value = all
  } catch (error) {
    console.error('Impossible de charger le catalogue :', error)
  } finally {
    loading.value = false
  }
}
onMounted(load)
// Page gardée en mémoire (App.vue) : au retour d'une modification, la liste est rafraîchie sur place
let firstActivation = true
onActivated(() => {
  if (firstActivation) firstActivation = false
  else load()
})
</script>
