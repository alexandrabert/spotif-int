<!-- Carte carrée d'une catégorie (logo de l'organisation, SVG en priorité) -->
<template>
  <button type="button" class="flex flex-col items-center gap-2 w-full" :aria-label="title" @click="$emit('click')">
    <div
      class="w-full aspect-square rounded-xl overflow-hidden flex items-center justify-center shadow-lg"
      :class="variant === 'category' ? 'bg-gris-fonce' : ''"
    >
      <div class="w-full h-full flex items-center justify-center md:p-10 p-5">
        <OrgLogo v-if="variant === 'category'" :src="imageUrl" class="w-full h-full object-contain" />
        <img v-else-if="imageUrl" :src="imageUrl" alt="" class="w-full h-full object-cover" />
        <slot name="icon" />
      </div>
    </div>
    <span v-if="variant !== 'category'" class="font-bold txt-s text-white truncate w-full text-center">
      {{ title }}
    </span>
  </button>
</template>

<script setup lang="ts">
import OrgLogo from './ui/OrgLogo.vue'

defineProps<{
  title: string
  imageUrl?: string | null
  variant: 'playlist' | 'category' | 'liked'
}>()
defineEmits(['click'])
</script>
