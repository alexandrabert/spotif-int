<!-- LoginView.vue -->
<template>
  <button @click="loginWithKeycloak">Se connecter via l'Association</button>
</template>

<script setup>
const loginWithKeycloak = () => {
  // On redirige vers le backend qui initie le flux
  window.location.href = "http://localhost:8000/login";
};
</script>