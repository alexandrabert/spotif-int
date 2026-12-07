<!--
  Choix de l'organisation d'un son en deux champs :
  1. l'association ou le club (recherche) ;
  2. si besoin, le mandat ou la liste de cette organisation (ex. INTv › Pinia Crewlada, BDE › Irkall).
  v-model = id de l'organisation la plus précise choisie.
-->
<template>
  <div class="flex flex-col gap-3">
    <OrganisationPicker
      :model-value="structureId"
      :organisations="structures"
      :placeholder="placeholder"
      :input-class="inputClass"
      @update:model-value="chooseStructure"
    />
    <select
      v-if="mandats.length"
      :value="mandatId ?? ''"
      :class="selectClass"
      aria-label="Mandat ou liste (facultatif)"
      @change="chooseMandat(($event.target as HTMLSelectElement).value)"
    >
      <option value="">{{ mandatPlaceholder }}</option>
      <option v-for="mandat in mandats" :key="mandat.id" :value="mandat.id">
        {{ mandat.nom }}{{ mandat.elue ? ' (mandat)' : '' }}
      </option>
    </select>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { TypeOrganisation, type Organisation } from '@/types'
import OrganisationPicker from './OrganisationPicker.vue'
import { childrenOf, indexById } from '@/utils/organisations'

const props = withDefaults(
  defineProps<{
    modelValue: number | null
    organisations: Organisation[]
    placeholder?: string
    inputClass?: string
    selectClass?: string
  }>(),
  { placeholder: 'Association ou club', inputClass: '', selectClass: '' },
)
const emit = defineEmits<{ 'update:modelValue': [value: number | null] }>()

const SUB_TYPES = [TypeOrganisation.MANDAT, TypeOrganisation.LISTE]
const isSub = (org: Organisation) => SUB_TYPES.includes(org.type)

const structures = computed(() => props.organisations.filter((org) => !isSub(org)))
const structureId = ref<number | null>(null)
const mandatId = ref<number | null>(null)

const mandats = computed(() =>
  structureId.value === null ? [] : childrenOf(structureId.value, props.organisations).filter(isSub),
)
const mandatPlaceholder = computed(() =>
  mandats.value.every((m) => m.type === TypeOrganisation.LISTE) ? 'Liste (facultatif)' : 'Mandat (facultatif)',
)

// Valeur venue du parent (ex. son existant dans l'édition admin) → les deux champs
watch(
  () => [props.modelValue, props.organisations] as const,
  ([id]) => {
    if (id === (mandatId.value ?? structureId.value)) return
    const org = id === null ? undefined : indexById(props.organisations).get(id)
    if (org && isSub(org) && org.parent_id !== null) {
      structureId.value = org.parent_id
      mandatId.value = org.id
    } else {
      structureId.value = org ? org.id : null
      mandatId.value = null
    }
  },
  { immediate: true },
)

function chooseStructure(id: number | null) {
  structureId.value = id
  mandatId.value = null
  emit('update:modelValue', id)
}

function chooseMandat(value: string) {
  mandatId.value = value ? Number(value) : null
  emit('update:modelValue', mandatId.value ?? structureId.value)
}
</script>
