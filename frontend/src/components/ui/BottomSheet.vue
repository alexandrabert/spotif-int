<!--
  Panneau commun : monte du bas sur mobile, fenêtre centrée sur ordinateur.
  Utilisé par les menus de musique, la playlist, le signalement et les confirmations.
-->
<template>
  <Teleport to="body">
    <Transition name="sheet-fade">
      <div v-if="open" class="fixed inset-0 z-[200] bg-black/60 backdrop-blur-sm" @click="$emit('close')" />
    </Transition>
    <Transition name="sheet">
      <div
        v-if="open"
        role="dialog"
        aria-modal="true"
        :aria-label="label"
        class="sheet fixed z-[201] inset-x-0 bottom-0 md:inset-auto md:left-1/2 md:top-1/2 md:w-[420px] bg-surface text-white rounded-t-[2rem] md:rounded-[2rem] shadow-2xl max-h-[85dvh] flex flex-col pb-[env(safe-area-inset-bottom)]"
        @click.stop
      >
        <div class="md:hidden mx-auto mt-3 h-1.5 w-10 rounded-full bg-white/20" aria-hidden="true" />
        <slot />
      </div>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
import { onBeforeUnmount, watch } from 'vue'

const props = defineProps<{ open: boolean; label: string }>()
const emit = defineEmits<{ close: [] }>()

// Échap ferme le panneau, où que soit le focus
const onKeydown = (event: KeyboardEvent) => event.key === 'Escape' && emit('close')
watch(
  () => props.open,
  (value) => (value ? document.addEventListener('keydown', onKeydown) : document.removeEventListener('keydown', onKeydown)),
  { immediate: true },
)
onBeforeUnmount(() => document.removeEventListener('keydown', onKeydown))
</script>
