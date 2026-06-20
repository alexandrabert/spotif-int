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
        class="absolute w-full h-1.5 bg-gray-600 rounded-lg appearance-none cursor-pointer accent-[#22CBEE] z-10 opacity-0 group-hover:opacity-100 transition-opacity"
      />
      <!-- Fond de la barre (custom) -->
      <div class="w-full h-1.5 bg-gray-700 rounded-lg overflow-hidden">
        <div 
          class="h-full bg-grey" 
          :style="{ width: `${progress}%` }"
        ></div>
      </div>
    </div>

    <!-- Temps (MM:SS) -->
    <div class="flex justify-between text-[10px] text-gray-400 font-medium">
      <span>{{ formatTime(currentTime) }}</span>
      <span>{{ formatTime(duration) }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  currentTime: number
  duration: number
  progress: number
}>()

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