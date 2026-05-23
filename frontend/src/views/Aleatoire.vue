<!-- src/views/Shuffle.vue -->
<template>
  <div class="p-8 md:m-5">
    <!-- Titre principal de la page -->
    <div 
      class="flex items-center gap-3 mb-6">
      <PlayIcon class="w-7 h-7 stroke-[url(#spotifint-gradient)]" />
      <h2 class="text-2xl font-bold">Lecture aléatoire</h2>
    </div>

    <SearchBar placeholder="Chercher dans les titres..." class="mb-5" />

    <!-- Liste des sons (exactement comme sur la page d'accueil) -->
    <div class="flex flex-col gap-4 md:pr-10 md:pl-10">
      <MusiqueLecteur 
        v-for="track in store.mockTracks" 
        :key="track.id" 
        :track="track" 
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { useMusicStore } from '../stores/musicStore'
import SearchBar from '../components/SearchBar.vue'
import { Play as PlayIcon, Heart as HeartIcon } from 'lucide-vue-next'
import MusiqueLecteur from '../components/MusiqueBar.vue'

const store = useMusicStore()

/**
 * Lance la lecture d'un morceau choisi au hasard dans la liste.
 */
function playRandom() {
  const tracks = store.mockTracks;
  if (tracks.length === 0) {
    // S'il n'y a aucune musique, on ne fait rien
    return;
  }
  
  // On choisit un index aléatoire
  const randomIndex = Math.floor(Math.random() * tracks.length);
  const randomTrack = tracks[randomIndex];
  
  // On utilise la fonction du store pour lancer la lecture
  store.playTrack(randomTrack);
}
</script>

<style scoped>
/* Pour s'assurer que le texte ne dépasse pas quand le titre est long */
.truncate {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>