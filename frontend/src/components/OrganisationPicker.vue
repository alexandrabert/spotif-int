<!-- Un seul champ avec recherche pour choisir une organisation à n'importe quel niveau -->
<template>
  <div ref="rootRef" class="relative">
    <div class="relative">
      <input
        ref="inputRef"
        :id="id"
        type="text"
        role="combobox"
        autocomplete="off"
        :aria-expanded="open"
        :aria-controls="listId"
        :aria-activedescendant="activeOptionId"
        :placeholder="placeholder"
        :value="open ? query : selectedLabel"
        :class="inputClass"
        class="w-full pr-10"
        @focus="openList"
        @click="openList"
        @input="onInput"
        @keydown="onKeydown"
      />
      <button
        v-if="modelValue !== null && !open"
        type="button"
        class="absolute right-3 top-1/2 -translate-y-1/2 p-1 text-gris-clair "
        aria-label="Effacer l'organisation choisie"
        @click="clear"
      >
        <X class="w-4 h-4" />
      </button>
      <ChevronDown v-else class="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gris-clair" />
    </div>

    <ul
      v-if="open"
      :id="listId"
      role="listbox"
      class="absolute z-30 mt-2 w-full max-h-72 overflow-y-auto rounded-xl bg-surface border border-white/10 shadow-2xl py-1"
    >
      <li v-if="filtered.length === 0" class="px-4 py-3 txt-s text-gris-clair">
        {{ organisations.length === 0 ? 'Chargement…' : 'Aucune organisation ne correspond' }}
      </li>
      <li
        v-for="({ org, depth, parents }, index) in filtered"
        :id="optionId(org.id)"
        :key="org.id"
        role="option"
        :aria-selected="org.id === modelValue"
        class="flex items-center justify-between gap-3 px-4 py-2.5 cursor-pointer txt-s"
        :class="index === active ? 'bg-white/10' : ''"
        :style="query ? undefined : { paddingLeft: `${1 + depth * 1.25}rem` }"
        @mousedown.prevent="select(org)"
        @mousemove="active = index"
      >
        <span class="truncate">
          <!-- En recherche, le chemin complet aide à distinguer ; sinon l'indentation suffit -->
          <span v-if="query && parents" class="text-gris-clair">{{ parents }}{{ PATH_SEPARATOR }}</span>
          <span :class="isStructure(org) ? 'font-bold' : ''">{{ org.nom }}</span>
        </span>
        <span class="flex items-center gap-2">
          <OrganisationTags :organisation="org" />
          <Check v-if="org.id === modelValue" class="w-4 h-4 text-bleu-clair" />
        </span>
      </li>
    </ul>
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, useId } from 'vue'
import { Check, ChevronDown, X } from 'lucide-vue-next'
import { TypeOrganisation, type Organisation } from '@/types'
import OrganisationTags from './OrganisationTags.vue'
import { PATH_SEPARATOR, ancestors, flattenTree, indexById, normalize, orgPath } from '@/utils/organisations'

const props = withDefaults(
  defineProps<{
    modelValue: number | null
    organisations: Organisation[]
    placeholder?: string
    inputClass?: string
    id?: string
  }>(),
  { placeholder: 'Organisation', inputClass: '', id: undefined },
)
const emit = defineEmits<{ 'update:modelValue': [value: number | null] }>()

// Associations et clubs en gras, mandats et listes en normal
const isStructure = (org: Organisation) => org.type === TypeOrganisation.ASSOCIATION || org.type === TypeOrganisation.CLUB

const listId = `org-list-${useId()}`
const optionId = (orgId: number) => `${listId}-${orgId}`

const rootRef = ref<HTMLElement | null>(null)
const inputRef = ref<HTMLInputElement | null>(null)
const open = ref(false)
const query = ref('')
const active = ref(0)

const byId = computed(() => indexById(props.organisations))
const tree = computed(() =>
  flattenTree(props.organisations).map(({ org, depth }) => {
    const parents = ancestors(org, byId.value)
      .map((o) => o.nom)
      .join(PATH_SEPARATOR)
    return { org, depth, parents, search: normalize(`${parents} ${org.nom}`) }
  }),
)

// Tous les mots tapés doivent apparaître dans le chemin : « bde irk » trouve « BDE et Listes › Irkall »
const filtered = computed(() => {
  const words = normalize(query.value).split(/\s+/).filter(Boolean)
  if (words.length === 0) return tree.value
  return tree.value.filter((item) => words.every((word) => item.search.includes(word)))
})

const activeOptionId = computed(() => {
  const item = open.value ? filtered.value[active.value] : undefined
  return item ? optionId(item.org.id) : undefined
})

const selectedLabel = computed(() => {
  const org = props.modelValue === null ? undefined : byId.value.get(props.modelValue)
  return org ? orgPath(org, byId.value) : ''
})

function openList() {
  if (open.value) return
  open.value = true
  query.value = ''
  const index = filtered.value.findIndex((item) => item.org.id === props.modelValue)
  active.value = Math.max(index, 0)
}

function close() {
  open.value = false
  query.value = ''
}

function onInput(event: Event) {
  query.value = (event.target as HTMLInputElement).value
  open.value = true
  active.value = 0
}

function select(org: Organisation) {
  emit('update:modelValue', org.id)
  close()
}

function clear() {
  emit('update:modelValue', null)
  inputRef.value?.focus()
}

function onKeydown(event: KeyboardEvent) {
  const count = filtered.value.length
  if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
    event.preventDefault()
    if (!open.value) return openList()
    if (count) active.value = (active.value + (event.key === 'ArrowDown' ? 1 : count - 1)) % count
  } else if (event.key === 'Enter' && open.value) {
    event.preventDefault() // ne soumet pas le formulaire
    const item = filtered.value[active.value]
    if (item) select(item.org)
  } else if (event.key === 'Escape' && open.value) {
    event.preventDefault()
    close()
  } else if (event.key === 'Tab') {
    close()
  }
}

function onClickOutside(event: MouseEvent) {
  if (rootRef.value && !rootRef.value.contains(event.target as Node)) close()
}
onMounted(() => document.addEventListener('mousedown', onClickOutside))
onBeforeUnmount(() => document.removeEventListener('mousedown', onClickOutside))
</script>
