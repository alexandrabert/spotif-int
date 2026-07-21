<template>
  <!-- Nav mobile : visible uniquement sur les petits écrans (md:hidden) -->
  <nav class="md:hidden pb-3 fixed bottom-0 left-0 w-full h-16 bg-[#121212] border-t border-gray-800 flex justify-around items-center px-4 z-50">
    
    <router-link to="/accueil" class="p-2 group">
      <Home 
        class="w-6 h-6 transition-all" 
        :class="route.path === '/accueil' ? 'stroke-[url(#spotifint-gradient)]' : 'text-gray-400 hover:text-white'" 
      />
    </router-link>

    <router-link to="/categories" class="p-2 group">
      <LayoutGrid 
        class="w-6 h-6 transition-all" 
        :class="route.path.startsWith('/categorie') ? 'stroke-[url(#spotifint-gradient)]' : 'text-gray-400 hover:text-white'" 
      />
    </router-link>

    <router-link to="/ajouter" class="p-2 group">
      <PlusCircle 
        class="w-6 h-6 transition-all" 
        :class="route.path === '/ajouter' ? 'stroke-[url(#spotifint-gradient)]' : 'text-gray-400 hover:text-white'" 
      />
    </router-link>

    <router-link to="/aleatoire" class="p-2 group">
      <Shuffle 
        class="w-6 h-6 transition-all" 
        :class="route.path === '/aleatoire' ? 'stroke-[url(#spotifint-gradient)]' : 'text-gray-400 hover:text-white'" 
      />
    </router-link>

    <router-link to="/profil"  class="p-2 group">
      <User 
        class="w-6 h-6 transition-all" 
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