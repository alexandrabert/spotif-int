<template>
  <div class="p-8 md:m-5 pb-32 lg:pb-12">
    
    <!-- GRILLE ET LOGO SPLIT VIEW -->
    <div class="flex flex-col lg:grid gap-12 lg:gap-20">
      
      <!-- PARTIE GAUCHE : RECHERCHE + GRILLE -->
      <div class="flex flex-col">
        <!-- CONTENEUR TITRE + RECHERCHE -->
        <!-- flex-col sur mobile, flex-row sur PC (lg) -->
        <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-6 mb-12">
          
          <!-- Titre (Partie Gauche) -->
          <div class="flex items-center gap-3">
            <MenuIcon class="w-7 h-7 fill-[url(#spotifint-gradient)] stroke-[url(#spotifint-gradient)]" />
            <h2 class="text-2xl font-bold text-white whitespace-nowrap">Les catégories :</h2>
          </div>

          <!-- Barre de recherche (Partie Droite) -->
          <!-- On lui donne une largeur fixe ou flexible sur PC pour ne pas qu'elle s'étale trop -->
          <div class="w-full lg:w-[400px]">
            <SearchBar 
              placeholder="Chercher une association, un son..."  
            />
          </div>
        </div>
        <!-- GRILLE 
             Mobile : 2 colonnes
             Desktop : 4 colonnes
        -->
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-10 lg:gap-10">
          <CarreCarte 
            v-for="catName in store.categories" 
            :key="catName"
            :title="catName"
            :imageUrl="store.getLogoByName(catName)"
            variant="category"
            @mouseenter="activeCategory = catName"
            @click="router.push(`/categorie/${catName}`)"
          />
        </div>
      </div>

      

    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useMusicStore } from '../stores/musicStore'
import { Menu as MenuIcon } from 'lucide-vue-next'
import SearchBar from '../components/SearchBar.vue'
import CarreCarte from '../components/CategorieCarte.vue'

const store = useMusicStore()
const router = useRouter()

// On initialise avec la première catégorie ou une par défaut
const activeCategory = ref(store.categories[0] || 'Spotif\'INT')
</script>

<style scoped>
/* Petit effet de lueur sur le logo actif */
.drop-shadow-glow {
  filter: drop-shadow(0 0 20px rgba(35, 203, 238, 0.3));
}
</style>