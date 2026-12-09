<!-- Liste vide : même présentation partout -->
<template>
  <div class="flex flex-col items-center text-center gap-2 py-2 px-4">
    <component :is="icon" class="w-8 h-8 text-gris-clair" aria-hidden="true" />
    <p class="txt-m font-bold text-gris-clair">{{ title }}</p>
    <p v-if="$slots.default" class="txt-s text-gris-clair max-w-sm"><slot /></p>
  </div>
</template>

<script setup lang="ts">
import type { Component } from 'vue'
import { Music } from 'lucide-vue-next'

withDefaults(defineProps<{ title: string; icon?: Component }>(), { icon: () => Music })
</script>
