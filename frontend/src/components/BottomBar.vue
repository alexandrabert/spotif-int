<template>
  <!-- Nav mobile : visible uniquement sur les petits écrans (md:hidden) -->
  <nav class="md:hidden pb-3 fixed bottom-0 left-0 w-full h-16 bg-[#121212] border-t border-gray-800 flex justify-around items-center px-4 z-50">
    
    <router-link to="/accueil" class="bottom-bar__link">
      <Home 
        class="bottom-bar__icon" 
        :class="route.path === '/accueil' ? 'stroke-[url(#spotifint-gradient)]' : 'text-gray-400 hover:text-white'" 
      />
    </router-link>

    <router-link to="/categories" class="bottom-bar__link">
      <LayoutGrid 
        class="bottom-bar__icon" 
        :class="route.path.startsWith('/categorie') ? 'stroke-[url(#spotifint-gradient)]' : 'text-gray-400 hover:text-white'" 
      />
    </router-link>

    <router-link to="/ajouter" class="bottom-bar__link">
      <PlusCircle 
        class="bottom-bar__icon" 
        :class="route.path === '/ajouter' ? 'stroke-[url(#spotifint-gradient)]' : 'text-gray-400 hover:text-white'" 
      />
    </router-link>

    <router-link to="/aleatoire" class="bottom-bar__link">
      <Shuffle 
        class="bottom-bar__icon" 
        :class="route.path === '/aleatoire' ? 'stroke-[url(#spotifint-gradient)]' : 'text-gray-400 hover:text-white'" 
      />
    </router-link>

    <router-link to="/profil"  class="bottom-bar__link">
      <User 
        class="bottom-bar__icon" 
        :class="route.path === '/profil' || route.path === '/moderation' || route.path.startsWith('/playlist') ? 'stroke-[url(#spotifint-gradient)]' : 'text-gray-400 hover:text-white'" 
      />
    </router-link>

  </nav>
</template>

<script setup lang="ts">
import { useRoute } from 'vue-router'
import { Home, LayoutGrid, PlusCircle, Shuffle, User } from 'lucide-vue-next'

const route = useRoute()
</script>