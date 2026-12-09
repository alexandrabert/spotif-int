<!--
  Ligne de musique commune (accueil, catégories, playlists, aléatoire, recherche, modération) :
  pochette, titre, « Par … », et à droite les actions de la page (slot).
-->
<template>
  <div class="flex items-center gap-3 min-w-0">
    <!-- Cliquable : un vrai bouton, utilisable au clavier -->
    <component
      :is="clickable ? 'button' : 'div'"
      v-bind="clickable ? { type: 'button' } : {}"
      class="flex items-center gap-3 flex-1 min-w-0 text-left rounded-xl"
      :class="clickable ? 'cursor-pointer' : ''"
      @click="clickable && $emit('open')"
    >
      <span class="block relative shrink-0" :class="compact ? 'w-12 h-12' : 'w-15 h-15'">
        <img
          :src="mediaUrl(track.cover) || '/logos/inconnu.svg'"
          alt=""
          class="w-full h-full rounded-xl bg-surface"
          :class="track.cover ? 'object-cover' : 'p-1 object-contain'"
        />
        <slot name="cover" />
      </span>
      <span class="flex flex-col min-w-0">
        <span class="font-bold txt-m truncate transition-colors duration-300" :class="highlight ? 'text-bleu-clair' : 'text-white'">
          {{ track.titre }}
        </span>
        <span class="txt-s text-gris-clair truncate">
          <slot name="subtitle">Par {{ orgName }}</slot>
        </span>
      </span>
    </component>
    <div v-if="$slots.default" class="flex items-center gap-2 shrink-0">
      <slot />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import type { Musique } from '@/types'
import { mediaUrl } from '@/utils/api'
import { getOrganisation } from '@/utils/organisations'

const props = defineProps<{ track: Musique; clickable?: boolean; highlight?: boolean; compact?: boolean }>()
defineEmits<{ open: [] }>()

const orgName = ref('…')
watch(
  () => props.track.organisation_id,
  async (id) => {
    try {
      orgName.value = (await getOrganisation(id)).nom
    } catch {
      orgName.value = 'Inconnu'
    }
  },
  { immediate: true },
)
</script>
