<!-- Header: Bonjour + Paramètres -->
<template>
  <header class="flex justify-between items-start mb-5 md:hidden">
    <div>
      <p class="text-sm font-medium text-gray-300">Coucou</p>
      <h1 class="text-2xl font-bold">{{ store.currentUser.prenom }} {{ store.currentUser.nom }}</h1>
    </div>
    <!--<button class="p-2">
      <SettingsIcon class="w-6 h-6 text-white" />
    </button>-->
  </header>
</template>

<script setup lang="ts">
import { useMusicStore } from '../stores/musicStore'
import { Settings as SettingsIcon } from 'lucide-vue-next'

const store = useMusicStore()
</script>