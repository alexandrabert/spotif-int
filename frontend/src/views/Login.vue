<!-- LoginView.vue -->
<template>
  <div class="flex flex-col items-center justify-center h-screen">
    <h1 class="page-title page-title--section mb-4">Connection avec MiNET</h1>
    <button @click="loginWithKeycloak" class="bg-blue-500 text-gray-300 px-4 py-2 rounded">Se connecter</button>
    <br>
    <a href="http://localhost:5173/accueil" class="text-blue-500 hover:underline">Accès rapide (temporaire)</a>
  </div>
</template>

<script setup>
const loginWithKeycloak = () => {
  // On redirige vers le backend qui initie le flux
  window.location.href = "http://localhost:8000/login";
};
</script>