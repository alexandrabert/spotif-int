<!-- Fenêtre de confirmation / d'erreur commune (voir utils/dialog.ts) -->
<template>
  <BottomSheet :open="dialogState.open" :label="dialogState.title" @close="closeDialog(false)">
    <div class="p-6 flex flex-col gap-3">
      <div class="flex items-start gap-3">
        <span
          class="w-10 h-10 shrink-0 rounded-xl flex items-center justify-center"
          :class="dialogState.danger || !dialogState.cancellable ? 'bg-rouge/20 text-rouge' : 'bg-bleu/20 text-bleu-clair'"
        >
          <TriangleAlert v-if="dialogState.danger || !dialogState.cancellable" class="w-5 h-5" />
          <CircleHelp v-else class="w-5 h-5" />
        </span>
        <div class="min-w-0">
          <p class="txt-m font-bold">{{ nbsp(dialogState.title) }}</p>
          <p v-if="dialogState.message" class="txt-s text-gris-clair mt-1 whitespace-pre-line">{{ nbsp(dialogState.message) }}</p>
        </div>
      </div>
      <div class="flex justify-end gap-2 mt-3">
        <button v-if="dialogState.cancellable" type="button" class="btn-secondary" @click="closeDialog(false)">
          {{ dialogState.cancelLabel }}
        </button>
        <button
          ref="confirmButton"
          type="button"
          :class="dialogState.danger ? 'btn-danger' : 'btn-primary'"
          @click="closeDialog(true)"
        >
          {{ dialogState.confirmLabel }}
        </button>
      </div>
    </div>
  </BottomSheet>
</template>

<script setup lang="ts">
import { nextTick, ref, watch } from 'vue'
import { CircleHelp, TriangleAlert } from 'lucide-vue-next'
import BottomSheet from './BottomSheet.vue'
import { closeDialog, dialogState } from '@/utils/dialog'

const confirmButton = ref<HTMLButtonElement | null>(null)
// Typographie française : « ? », « : », « ! » ne partent pas seuls à la ligne
const nbsp = (text: string) => text.replace(/ ([?:!;»])/g, '\u00a0$1').replace(/« /g, '«\u00a0')
watch(
  () => dialogState.open,
  async (open) => {
    if (!open) return
    await nextTick()
    confirmButton.value?.focus()
  },
)
</script>
