<!--
  Ajout d'une organisation (admin) : nom, rattachement, type et logo.
  Deux usages :
    - modération (sans `parent`) : une asso, ou un club (indépendant ou rattaché à une asso) ;
    - page d'une asso / d'un club (`parent` fixé) : ses listes et mandats (asso), ses crews ou mandats (club).
  Mêmes règles que le backend (services/organisations.py). Mandats de club et crews n'ont pas de logo :
  ils sont cités comme auteurs avec le logo du parent.
-->
<template>
  <form class="flex flex-col gap-4 bg-surface p-5 rounded-[1.75rem]" @submit.prevent="submit">
    <div class="flex flex-col gap-2">
      <label :for="`${id}-nom`" :class="LABEL_CLASS">Nom</label>
      <input :id="`${id}-nom`" v-model="nom" type="text" maxlength="60" required class="field" placeholder="Ex. Absinthe" />
    </div>

    <div v-if="!fixedParent" class="flex flex-col gap-2">
      <label :for="`${id}-parent`" :class="LABEL_CLASS">Rattachée à une asso (facultatif)</label>
      <OrganisationPicker
        :id="`${id}-parent`"
        v-model="parentId"
        :organisations="parentCandidates"
        placeholder="Aucune : asso ou club indépendant"
        input-class="field"
      />
    </div>

    <div class="flex flex-col gap-2">
      <label :for="`${id}-type`" :class="LABEL_CLASS">Type</label>
      <select :id="`${id}-type`" v-model="type" class="field">
        <option v-for="t in allowedTypes" :key="t" :value="t">{{ TYPE_TEXT[t] }}</option>
      </select>
      <p class="txt-xs text-gris-clair px-1">{{ typeHelp }}</p>
    </div>

    <div class="flex flex-col gap-2">
      <label :for="`${id}-lien`" :class="LABEL_CLASS">Lien (facultatif)</label>
      <input :id="`${id}-lien`" v-model="lien" type="url" maxlength="300" class="field" placeholder="https://…" />
    </div>

    <div v-if="hasLogo" class="flex flex-col gap-2">
      <span :id="`${id}-logo`" :class="LABEL_CLASS">Logo</span>
      <button
        type="button"
        :aria-labelledby="`${id}-logo`"
        class="field flex items-center gap-3 text-left text-gris-clair"
        @click="logoInput?.click()"
      >
        <img v-if="logoPreview" :src="logoPreview" alt="" class="w-10 h-10 object-contain shrink-0" />
        <ImageIcon v-else class="w-5 h-5 shrink-0" aria-hidden="true" />
        <span class="flex-1 truncate" :class="logoFile ? 'text-white' : ''">{{ logoFile?.name ?? 'Ajouter un logo' }}</span>
        <Upload class="w-5 h-5 shrink-0" aria-hidden="true" />
      </button>
      <input ref="logoInput" type="file" accept=".svg,.png,.jpg,.jpeg,.webp" class="hidden" @change="pickLogo" />
      <p class="txt-xs text-gris-clair px-1">SVG de préférence (sinon png, jpg ou webp) · 5 Mo max</p>
    </div>

    <p v-if="error" role="alert" class="txt-s text-rouge bg-rouge/10 border border-rouge/30 rounded-xl p-3">{{ error }}</p>

    <div class="flex justify-end gap-2">
      <button type="button" class="btn-secondary" @click="$emit('cancel')">Annuler</button>
      <button type="submit" class="btn-primary" :disabled="busy || nom.trim().length < 2">
        {{ busy ? 'Ajout…' : 'Ajouter' }}
      </button>
    </div>
  </form>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, ref, useId, watch } from 'vue'
import { Image as ImageIcon, Upload } from 'lucide-vue-next'
import OrganisationPicker from '@/components/OrganisationPicker.vue'
import { TypeOrganisation, type Organisation } from '@/types'
import { apiFetch } from '@/utils/api'
import { canHaveLogo } from '@/utils/organisations'
import { apiErrorMessage } from '@/stores/playlists'

const props = defineProps<{
  organisations: Organisation[]
  /** Asso ou club dont on ajoute une liste / un mandat / un crew */
  parent?: Organisation | null
}>()
const emit = defineEmits<{ created: [org: Organisation]; cancel: [] }>()

const T = TypeOrganisation
const LABEL_CLASS = 'txt-xs font-bold uppercase tracking-widest text-gris-clair ml-1'
const TYPE_TEXT: Record<TypeOrganisation, string> = {
  [T.ASSOCIATION]: 'Asso',
  [T.CLUB]: 'Club',
  [T.LISTE]: 'Liste de campagne',
  [T.MANDAT]: 'Mandat',
  [T.CREW]: 'Crew',
}

const id = `org-form-${useId()}`
const nom = ref('')
const fixedParent = props.parent ?? null
const parentId = ref<number | null>(fixedParent?.id ?? null)
const type = ref<TypeOrganisation>(T.ASSOCIATION)
const lien = ref('')
const logoFile = ref<File | null>(null)
const logoInput = ref<HTMLInputElement | null>(null)
const busy = ref(false)
const error = ref('')

// Dans la modération, un club peut être rattaché à une asso (ex. INTv au BDE)
const parentCandidates = computed(() => props.organisations.filter((o) => o.type === T.ASSOCIATION))
const parent = computed(() => fixedParent ?? props.organisations.find((o) => o.id === parentId.value) ?? null)

const allowedTypes = computed<TypeOrganisation[]>(() => {
  if (!fixedParent) return parent.value ? [T.CLUB] : [T.ASSOCIATION, T.CLUB]
  if (fixedParent.type === T.ASSOCIATION) return [T.LISTE, T.MANDAT]
  return [T.CREW, T.MANDAT]
})

// Type proposé : liste si l'asso a des campagnes (BDE, ASINT), crew sous INTv, sinon mandat
function suggestType(): TypeOrganisation {
  if (!fixedParent) return parent.value ? T.CLUB : T.ASSOCIATION
  const has = (t: TypeOrganisation) => props.organisations.some((o) => o.parent_id === fixedParent.id && o.type === t)
  if (fixedParent.type === T.ASSOCIATION) return has(T.LISTE) || !has(T.MANDAT) ? T.LISTE : T.MANDAT
  return has(T.CREW) ? T.CREW : T.MANDAT
}
type.value = suggestType()
watch(parentId, () => (type.value = suggestType()))

const hasLogo = computed(() => canHaveLogo(type.value, parent.value?.type ?? null))
const typeHelp = computed(() => {
  switch (type.value) {
    case T.ASSOCIATION:
      return 'Association principale (BDE et Listes, ASINT, MiNET…), avec son logo.'
    case T.CLUB:
      return 'Club (indépendant ou rattaché à une asso), avec son logo.'
    case T.LISTE:
      return "Liste de campagne, avec son logo. Après l'élection, choisis laquelle est devenue le mandat."
    case T.CREW:
      return "Crew de l'année d'INTv. Pas de logo : cité comme auteur, avec le logo d'INTv."
    default:
      return hasLogo.value
        ? "Mandat de l'année de l'asso (ex. la liste élue), avec son logo."
        : "Mandat de l'année du club. Pas de logo : cité comme auteur, avec le logo du club."
  }
})

const logoPreview = ref('')
watch(logoFile, (file) => {
  if (logoPreview.value) URL.revokeObjectURL(logoPreview.value)
  logoPreview.value = file ? URL.createObjectURL(file) : ''
})
onBeforeUnmount(() => logoPreview.value && URL.revokeObjectURL(logoPreview.value))

function pickLogo(event: Event) {
  const file = (event.target as HTMLInputElement).files?.[0] ?? null
  if (file && file.size > 5 * 1024 * 1024) {
    error.value = 'Logo trop lourd : 5 Mo maximum.'
    return
  }
  error.value = ''
  if (file) logoFile.value = file
}

async function submit() {
  busy.value = true
  error.value = ''
  const form = new FormData()
  form.append('nom', nom.value.trim())
  form.append('type', type.value)
  if (parentId.value !== null) form.append('parent_id', String(parentId.value))
  if (lien.value.trim()) form.append('lien', lien.value.trim())
  if (hasLogo.value && logoFile.value) form.append('logo_file', logoFile.value)
  try {
    const res = await apiFetch('/organisations', { method: 'POST', body: form })
    if (!res.ok) {
      error.value = await apiErrorMessage(res)
      return
    }
    emit('created', await res.json())
  } catch {
    error.value = 'Serveur injoignable, vérifie ta connexion.'
  } finally {
    busy.value = false
  }
}
</script>
