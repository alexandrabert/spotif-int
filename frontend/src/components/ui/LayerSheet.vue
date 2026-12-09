<!--
  Calque qui remonte par-dessus la page (ex. la modération sur le profil).
  On le ferme en faisant glisser son en-tête vers le bas, avec la flèche ou Échap.
-->
<template>
  <div class="fixed inset-0 z-[60] md:left-72" role="dialog" aria-modal="true" :aria-label="title">
    <div class="absolute inset-0 bg-black/50 layer-backdrop" :style="{ opacity: backdropOpacity }" @click="close" />
    <div
      ref="panel"
      class="layer-panel absolute inset-x-0 bottom-0 top-4 md:top-8 bg-fond rounded-t-[2rem] shadow-2xl flex flex-col overflow-hidden"
      :style="panelStyle"
    >
      <!-- En-tête : le glisser vers le bas pour revenir à la page -->
      <header class="shrink-0 px-6 pt-6 pb-4 cursor-grab active:cursor-grabbing touch-none select-none" v-on="handlers" @dragstart.prevent>
        <div class="flex items-center gap-3">
          <component :is="icon" v-if="icon" class="page-heading__icon page-heading__icon--gradient" />
          <h1 class="page-title page-title--section flex-1 min-w-0 truncate">{{ title }}</h1>
          <button type="button" class="btn-icon" aria-label="Fermer" @click="close">
            <ChevronDown class="w-6 h-6" />
          </button>
        </div>
      </header>
      <div class="flex-1 overflow-y-auto [scrollbar-gutter:stable] px-6 md:px-10 pb-16">
        <slot />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, type Component } from 'vue'
import { ChevronDown } from 'lucide-vue-next'
import { useDragToClose } from '@/utils/dragToClose'

defineProps<{ title: string; icon?: Component }>()
const emit = defineEmits<{ close: [] }>()

const panel = ref<HTMLElement | null>(null)
const closing = ref(false)
const { offset, dragging, handlers } = useDragToClose(close)

const panelStyle = computed(() => {
  if (closing.value) return { transform: 'translateY(100%)', transition: 'transform 0.25s ease-in' }
  if (!offset.value) return {}
  return { transform: `translateY(${offset.value}px)`, transition: dragging.value ? 'none' : 'transform 0.25s ease-out' }
})
const backdropOpacity = computed(() => {
  if (closing.value) return 0
  const height = panel.value?.offsetHeight || 800
  return 1 - Math.min(offset.value / height, 1)
})

function close() {
  if (closing.value) return
  closing.value = true
  window.setTimeout(() => emit('close'), 240)
}

const onKeydown = (event: KeyboardEvent) => event.key === 'Escape' && close()
onMounted(() => document.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => document.removeEventListener('keydown', onKeydown))
</script>

<style scoped>
.layer-backdrop {
  transition: opacity 0.25s ease;
}
</style>
