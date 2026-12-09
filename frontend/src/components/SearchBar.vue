<!-- src/components/SearchBar.vue -->
<template>
  <div class="relative w-full">
    <SearchIcon class="w-5 h-5 absolute left-3 top-1/2 transform -translate-y-1/2 text-gris-clair pointer-events-none" />
    <input 
      type="text" 
      :value="modelValue"
      @input="$emit('update:modelValue', ($event.target as HTMLInputElement).value)"
      :placeholder="props.placeholder" 
      class="w-full bg-gris-fonce text-white txt-m rounded-xl py-3 pl-10 pr-4 placeholder:text-gris-clair focus:outline-none focus:ring-2 focus:ring-bleu"
    >
    <slot name="results" />
  </div>
</template>

<script setup lang="ts">
import { Search as SearchIcon } from 'lucide-vue-next'

const props = withDefaults(defineProps<{
  placeholder?: string
  modelValue?: string
}>(), {
  placeholder: '',
  modelValue: '',
})

defineEmits<{
  'update:modelValue': [value: string]
}>()
</script>