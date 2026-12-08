<template>
  <div class="flex flex-col w-full gap-1">
    <!-- Barre de progression -->
    <div class="relative w-full group">
      <input 
        type="range"
        min="0"
        :max="duration"
        :value="currentTime"
        @input="onInput"
        aria-label="Position dans le son"
        class="absolute w-full h-1.5 bg-gray-600 rounded-lg appearance-none cursor-pointer accent-[#22CBEE] z-10 opacity-0 transition-opacity"
        :class="variant === 'white' ? 'h-4 -top-1.5' : 'group-hover:opacity-100'"
      />
      <!-- Fond de la barre (custom) -->
      <div class="w-full rounded-lg overflow-hidden" :class="variant === 'white' ? 'h-1 bg-white/15' : 'h-1.5 bg-gray-700'">
        <div class="h-full" :class="variant === 'white' ? 'bg-white' : 'bg-blue-400'" :style="{ width: safeProgress + '%' }"></div>
      </div>
      <!-- Pastille de position, toujours visible dans le lecteur plein écran -->
      <div
        v-if="variant === 'white'"
        class="pointer-events-none absolute top-1/2 w-3 h-3 -mt-1.5 -ml-1.5 rounded-full bg-white shadow"
        :style="{ left: safeProgress + '%' }"
      />
    </div>

    <!-- Temps (MM:SS) -->
    <div class="flex justify-between text-[10px] text-gray-400 font-medium">
      <span>{{ formatTime(currentTime) }}</span>
      <span>{{ formatTime(duration) }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
const props = withDefaults(
  defineProps<{
    currentTime: number
    duration: number
    progress: number
    variant?: 'blue' | 'white'
  }>(),
  { variant: 'blue' },
)
const safeProgress = computed(() => (Number.isFinite(props.progress) ? Math.min(100, Math.max(0, props.progress)) : 0))

const emit = defineEmits(['seek'])

function onInput(e: Event) {
  const target = e.target as HTMLInputElement
  emit('seek', parseFloat(target.value))
}

function formatTime(seconds: number) {
  if (!seconds) return "0:00"
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins}:${secs.toString().padStart(2, '0')}`
}
</script>

<style scoped>
/* Style pour masquer le slider natif tout en gardant l'interaction */
input[type="range"] {
  -webkit-appearance: none;
  background: transparent;
}
input[type="range"]::-webkit-slider-thumb {
  -webkit-appearance: none;
  height: 12px;
  width: 12px;
  border-radius: 50%;
  background: white;
  cursor: pointer;
}
</style>