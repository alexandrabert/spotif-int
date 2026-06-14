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

        </div>
        <!-- GRILLE 
             Mobile : 2 colonnes
             Desktop : 4 colonnes
        -->
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-10 lg:gap-10">
          <CategorieCard 
            v-for="org in categories" 
            :key="org.id" 
            :title="org.nom" 
            :imageUrl="org.logo || '/logos/default.png'" variant="category" 
            @click="router.push(`/categorie/${org.id}`)"  
          />
        </div>
      </div>

      

    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import CategorieCard from '../components/CategorieCarte.vue'
import type { Organisation } from '@/types'
import SearchBar from '../components/SearchBar.vue'
import { Menu as MenuIcon } from 'lucide-vue-next'
import {apihost} from '@/utils/api'

const router = useRouter()
const categories = ref<Organisation[]>([])

async function fetchCategories() {
  try {
    const response = await fetch(`${apihost}/organisations/list`)
    if (!response.ok) throw new Error('Erreur réseau')
    categories.value = await response.json()
    console.log("Catégories chargées :", categories.value)
  } catch (error) {
    console.error("Erreur :", error)
  }
}

onMounted(fetchCategories)
</script>

<style scoped>
/* Petit effet de lueur sur le logo actif */
.drop-shadow-glow {
  filter: drop-shadow(0 0 20px rgba(35, 203, 238, 0.3));
}
</style>