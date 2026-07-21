<!-- LoginView.vue -->
<template>
  <h1>Connecttion avec MiNET</h1>
  <a href="http://localhost:5173/accueil">Accès rapide temporaire</a>
  <br>
  <button @click="loginWithKeycloak">Se connecter</button>
</template>

<script setup>
const loginWithKeycloak = () => {
  // On redirige vers le backend qui initie le flux
  window.location.href = "http://localhost:8000/login";
};
</script>