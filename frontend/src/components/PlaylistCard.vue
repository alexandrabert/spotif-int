<!--
  Carte d'une playlist (profil) : pochette carrée, nom, nombre de musiques.
  Pochette : 1 musique -> sa cover ; 2 ou 3 -> les 2 premières en damier 2x2 ;
  4 et plus -> les 4 premières en 2x2.
-->
<template>
  <button type="button" class="flex flex-col items-center gap-2 w-full min-w-0 text-center" @click="$emit('click')">
    <span
      class="w-full aspect-square rounded-xl overflow-hidden flex items-center justify-center"
      :class="highlight ? 'bg-gradient-to-br from-bleu to-bleu-clair' : 'bg-gris-fonce'"
    >
      <img v-if="tiles.length === 1" :src="mediaUrl(tiles[0])" alt="" class="w-full h-full object-cover" />
      <span v-else-if="tiles.length === 4" class="grid grid-cols-2 grid-rows-2 w-full h-full">
        <img v-for="(src, i) in tiles" :key="i" :src="mediaUrl(src)" alt="" class="w-full h-full object-cover" />
      </span>
      <component :is="icon" v-else class="w-1/3 h-1/3" :class="highlight ? 'text-white' : 'text-gris-clair'" />
    </span>
    <span class="font-bold txt-s line-clamp-2 break-words w-full">{{ title }}</span>
    <span class="txt-xs text-gris-clair -mt-2">{{ count }} musique{{ count > 1 ? 's' : '' }}</span>
  </button>
</template>

<script setup lang="ts">
import { computed, type Component } from 'vue'
import { ListMusic } from 'lucide-vue-next'
import { mediaUrl } from '@/utils/api'

const props = withDefaults(
  defineProps<{ title: string; count: number; covers?: string[]; icon?: Component; highlight?: boolean }>(),
  { covers: () => [], icon: () => ListMusic, highlight: false },
)
defineEmits<{ click: [] }>()

// Cases à afficher : 1 image, ou 4 cases d'un damier 2x2
const tiles = computed(() => {
  const covers = props.covers
  if (covers.length === 0) return []
  if (covers.length === 1) return [covers[0]]
  if (covers.length < 4) return [covers[0], covers[1], covers[1], covers[0]] // 2 covers en diagonale
  return covers.slice(0, 4)
})
</script>
