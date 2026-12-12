<!-- « Coucou » + nom : en haut de l'accueil sur mobile (sur ordinateur, il est dans la barre latérale) -->
<template>
  <header class="mb-5 md:hidden">
    <p class="txt-s text-gris-clair">Coucou</p>
    <h1 class="page-title page-title--section truncate">{{ auth.displayName || 'toi' }}</h1>
  </header>
</template>

<script setup lang="ts">
import { useAuthStore } from '../stores/user'

const auth = useAuthStore()
</script>
