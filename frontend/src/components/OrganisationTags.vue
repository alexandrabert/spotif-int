<!-- Type de l'organisation + tag « Mandat » pour la liste BDE gagnante -->
<template>
  <span class="inline-flex items-center gap-1.5 shrink-0">
    <span v-if="showType" class="text-[10px] font-bold uppercase tracking-wider px-1.5 py-0.5 rounded bg-white/10 text-gray-300">
      {{ TYPE_LABELS[organisation.type] ?? organisation.type }}
    </span>
    <span
      v-if="organisation.elue"
      class="text-[10px] font-bold uppercase tracking-wider px-1.5 py-0.5 rounded bg-gradient-to-r from-[#2566EB] to-[#22CBEE] text-white"
      title="Liste élue : elle porte le mandat"
    >
      Mandat
    </span>
  </span>
</template>

<script setup lang="ts">
import type { Organisation } from '@/types'
import { TYPE_LABELS } from '@/utils/organisations'

withDefaults(defineProps<{ organisation: Organisation; showType?: boolean }>(), { showType: true })
</script>
