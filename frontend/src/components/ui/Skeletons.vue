<!--
  Squelettes de chargement : même forme que les éléments attendus.
  variant : musique (ligne de musique), carte (carré + nom), vedette (grande carte),
            ligne (ligne de modération), texte (quelques lignes)
-->
<template>
  <div :class="wrapperClass" aria-busy="true" aria-label="Chargement">
    <template v-for="i in count" :key="i">
      <div v-if="variant === 'musique'" class="flex items-center gap-3 py-1">
        <div class="skeleton w-15 h-15 shrink-0" />
        <div class="flex-1 flex flex-col gap-2">
          <div class="skeleton h-4 w-1/2" />
          <div class="skeleton h-3 w-1/4" />
        </div>
        <div class="skeleton w-11 h-11 !rounded-full shrink-0" />
      </div>
      <div v-else-if="variant === 'carte'" class="flex flex-col items-center gap-2 w-full">
        <div class="skeleton w-full aspect-square" />
        <div v-if="withLabel" class="skeleton h-3 w-2/3" />
      </div>
      <div v-else-if="variant === 'vedette'" class="skeleton w-full max-w-[290px] aspect-square" />
      <div v-else-if="variant === 'ligne'" class="bg-surface rounded-[1.75rem] p-4 flex items-center gap-4">
        <div class="skeleton w-14 h-14 shrink-0" />
        <div class="flex-1 flex flex-col gap-2">
          <div class="skeleton h-4 w-1/3" />
          <div class="skeleton h-3 w-1/5" />
        </div>
        <div class="skeleton w-24 h-9 shrink-0" />
      </div>
      <div v-else class="skeleton h-4" :style="{ width: `${90 - (i % 3) * 20}%` }" />
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(
  defineProps<{ variant?: 'musique' | 'carte' | 'vedette' | 'ligne' | 'texte'; count?: number; withLabel?: boolean; gridClass?: string }>(),
  { variant: 'musique', count: 5, withLabel: false, gridClass: '' },
)

const wrapperClass = computed(() => {
  if (props.gridClass) return props.gridClass
  return props.variant === 'carte' ? 'grid grid-cols-2 lg:grid-cols-4 gap-10' : 'flex flex-col gap-4'
})
</script>
