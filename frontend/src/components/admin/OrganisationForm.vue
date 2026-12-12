<!--
  Ajout d'une organisation (admin) : nom, rattachement, type et logo.
  Mêmes règles que le backend (services/organisations.py) :
    sans parent → asso ou club ; sous une asso → club, liste ou mandat ; sous un club → crew ou mandat.
  Seuls les assos, clubs et listes ont un logo : mandats et crews sont cités comme auteurs avec le logo du parent.
-->
<template>
  <form class="flex flex-col gap-4 bg-surface p-5 rounded-[1.75rem]" @submit.prevent="submit">
    <div class="flex flex-col gap-2">
      <label :for="`${id}-nom`" :class="LABEL_CLASS">Nom</label>
      <input :id="`${id}-nom`" v-model="nom" type="text" maxlength="60" required class="field" placeholder="Ex. Absinthe" />
    </div>

    <div class="flex flex-col gap-2">
      <label :for="`${id}-parent`" :class="LABEL_CLASS">Rattachée à (facultatif)</label>
      <OrganisationPicker
        :id="`${id}-parent`"
        v-model="parentId"
        :organisations="parentCandidates"
        placeholder="Aucune : organisation principale"
        input-class="field"
      />
    </div>

    <div class="flex flex-col gap-2">
      <label :for="`${id}-type`" :class="LABEL_CLASS">Type</label>
      <select :id="`${id}-type`" v-model="type" class="field">
        <option v-for="t in allowedTypes" :key="t" :value="t">{{ TYPE_TEXT[t] }}</option>
      </select>
      <p class="txt-xs text-gris-clair px-1">{{ TYPE_HELP[type] }}</p>
    </div>

    <label v-if="type === TypeOrganisation.LISTE" class="flex items-center gap-3 txt-s cursor-pointer">
      <input v-model="elue" type="checkbox" class="w-5 h-5 accent-bleu" />
      Liste élue (tag « Mandat »)
    </label>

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
import { apiErrorMessage } from '@/stores/playlists'

const props = defineProps<{ organisations: Organisation[] }>()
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
const TYPE_HELP: Record<TypeOrganisation, string> = {
  [T.ASSOCIATION]: 'Association principale, avec son logo.',
  [T.CLUB]: 'Club, indépendant ou rattaché à une asso, avec son logo.',
  [T.LISTE]: 'Liste de campagne (BDE), chacune avec son logo.',
  [T.MANDAT]: "Pas de logo : seulement cité comme auteur, avec le logo de l'organisation parente.",
  [T.CREW]: "Crew d'INTv. Pas de logo : seulement cité comme auteur, avec le logo d'INTv.",
}
const WITH_LOGO = [T.ASSOCIATION, T.CLUB, T.LISTE]

const id = `org-form-${useId()}`
const nom = ref('')
const parentId = ref<number | null>(null)
const type = ref<TypeOrganisation>(T.ASSOCIATION)
const elue = ref(false)
const lien = ref('')
const logoFile = ref<File | null>(null)
const logoInput = ref<HTMLInputElement | null>(null)
const busy = ref(false)
const error = ref('')

// Seuls les assos et clubs peuvent avoir des sous-organisations
const parentCandidates = computed(() => props.organisations.filter((o) => o.type === T.ASSOCIATION || o.type === T.CLUB))
const parent = computed(() => props.organisations.find((o) => o.id === parentId.value) ?? null)

const allowedTypes = computed<TypeOrganisation[]>(() => {
  if (!parent.value) return [T.ASSOCIATION, T.CLUB]
  if (parent.value.type === T.ASSOCIATION) return [T.LISTE, T.MANDAT, T.CLUB]
  return [T.CREW, T.MANDAT]
})

// Type proposé : celui des autres sous-organisations du parent (listes du BDE, crews d'INTv), sinon mandat
watch(parentId, () => {
  const siblings = props.organisations.filter((o) => o.parent_id === parentId.value && o.type !== T.CLUB)
  const usual = siblings[0]?.type
  type.value = usual && allowedTypes.value.includes(usual) ? usual : parent.value ? T.MANDAT : T.ASSOCIATION
})

const hasLogo = computed(() => WITH_LOGO.includes(type.value))
watch(type, () => {
  if (type.value !== T.LISTE) elue.value = false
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
  if (elue.value) form.append('elue', 'true')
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
