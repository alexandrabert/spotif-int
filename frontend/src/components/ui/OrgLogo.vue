<!--
  Logo d'une organisation : la version SVG d'abord (même nom, extension .svg),
  sinon le PNG, sinon le logo « inconnu ».
-->
<template>
  <img :src="candidates[index]" :alt="alt" @error="next" />
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { mediaUrl } from '@/utils/api'

const props = withDefaults(defineProps<{ src?: string | null; alt?: string }>(), { src: null, alt: '' })
const UNKNOWN = '/logos/inconnu.svg'

const candidates = computed(() => {
  const list: string[] = []
  const src = mediaUrl(props.src) // logos envoyés par les admins : servis par le backend
  if (src) {
    if (!src.includes('/media/') && /\.(png|jpe?g|webp)$/i.test(src)) list.push(src.replace(/\.(png|jpe?g|webp)$/i, '.svg'))
    list.push(src)
  }
  list.push(UNKNOWN)
  return list
})

const index = ref(0)
watch(() => props.src, () => (index.value = 0))

function next() {
  if (index.value < candidates.value.length - 1) index.value++
}
</script>
