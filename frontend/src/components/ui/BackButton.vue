<!-- Flèche de retour (même bouton sur toutes les pages de détail) -->
<template>
  <button type="button" class="p-2 -ml-2 rounded-full shrink-0" aria-label="Retour" @click="goBack">
    <ArrowLeft class="w-8 h-8 stroke-white" />
  </button>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { ArrowLeft } from 'lucide-vue-next'

const props = defineProps<{ fallback?: string }>()
const router = useRouter()

// Arrivée directe sur la page (lien partagé) : pas d'historique, on va à la page parente
function goBack() {
  if (window.history.state?.back) router.back()
  else router.push(props.fallback ?? '/accueil')
}
</script>
