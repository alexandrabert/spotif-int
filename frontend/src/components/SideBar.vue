<template>
  <!-- La sidebar est fixe, prend toute la hauteur, avec un fond un peu plus clair que le fond principal -->
  <aside class="w-72 h-full px-6 py-5 bg-surface flex flex-col justify-between border-r border-gris-fonce">

      <!-- LOGO -->
    

    <!-- NAVIGATION HAUT -->
    <nav class="flex flex-col gap-2">
      <router-link to="/accueil" class="flex items-center gap-3 mb-2 px-1 pr-4 min-w-0" aria-label="Accueil">
        <BrandLogo variant="icon" alt="" class="w-11 h-11 shrink-0" />
        <BrandLogo variant="texte" class="h-6 w-auto max-w-full min-w-0" />
      </router-link>

      <!-- Coucou + nom (sur mobile, il est en haut de l'accueil) -->
      <div class="px-2 my-6 min-w-0">
        <p class="txt-xs text-gris-clair">Coucou</p>
        <p class="txt-l font-bold text-white truncate">{{ auth.displayName || 'toi' }}</p>
      </div>

      <router-link to="/accueil" class="flex items-center gap-4 p-2 rounded-xl transition-colors group" :class="route.path === '/accueil' ? 'text-white' : 'text-gris-clair '">
        <Home class="page-heading__icon page-heading__icon--sm transition-all" :class="route.path === '/accueil' ? 'stroke-[url(#spotifint-gradient)]' : 'stroke-gris-clair'" />
        <span class="font-bold txt-s" :class="route.path === '/accueil' ? 'text-white' : 'text-gris-clair '">Accueil</span>
      </router-link>

      <router-link to="/categories" class="flex items-center gap-4 p-2 rounded-xl transition-colors group" :class="route.path.startsWith('/categorie') ? 'text-white' : 'text-gris-clair '">
        <LayoutGrid class="page-heading__icon page-heading__icon--sm transition-all" :class="route.path.startsWith('/categorie') ? 'stroke-[url(#spotifint-gradient)]' : 'stroke-gris-clair'" />
        <span class="font-bold txt-s" :class="route.path.startsWith('/categorie') ? 'text-white' : 'text-gris-clair '">Catégories</span>
      </router-link>

      <router-link to="/ajouter" class="flex items-center gap-4 p-2 rounded-xl transition-colors group" :class="route.path === '/ajouter' ? 'text-white' : 'text-gris-clair '">
        <PlusCircle class="page-heading__icon page-heading__icon--sm transition-all" :class="route.path === '/ajouter' ? 'stroke-[url(#spotifint-gradient)]' : 'stroke-gris-clair'" />
        <span class="font-bold txt-s" :class="route.path === '/ajouter' ? 'text-white' : 'text-gris-clair '">Ajouter une musique</span>
      </router-link>

      <router-link to="/aleatoire" class="flex items-center gap-4 p-2 rounded-xl transition-colors group" :class="route.path === '/aleatoire' ? 'text-white' : 'text-gris-clair '">
        <Shuffle class="page-heading__icon page-heading__icon--sm transition-all" :class="route.path === '/aleatoire' ? 'stroke-[url(#spotifint-gradient)]' : 'stroke-gris-clair'" />
        <span class="font-bold txt-s" :class="route.path === '/aleatoire' ? 'text-white' : 'text-gris-clair '">Aléatoire</span>
      </router-link>

      <router-link to="/profil" class="flex items-center gap-4 p-2 rounded-xl transition-colors group" 
        :class="route.path.startsWith('/profil') || route.path.startsWith('/moderation') || route.path.startsWith('/playlist') ? 'text-white' : 'text-gris-clair '">
        <User class="page-heading__icon page-heading__icon--sm transition-all" :class="route.path.startsWith('/profil') ? 'stroke-[url(#spotifint-gradient)]' : 'stroke-gris-clair'" />
        <span class="font-bold txt-s" :class="route.path.startsWith('/profil') ? 'text-white' : 'text-gris-clair '">Profil</span>
      </router-link>
    </nav>

    <div class="p-6 pb-8">
      <MiniPlayerDesktop v-if="musicStore.currentTrack" 
        :currentTrack="musicStore.currentTrack"  
      />
      
    </div>
  </aside>
</template>

<script setup lang="ts">
import { useRoute } from 'vue-router'
import { musicState } from '../stores/musics' 
const musicStore = musicState()
import MiniPlayerDesktop from '../components/MiniPlayerDesktop.vue'
import BrandLogo from './ui/BrandLogo.vue'
import { useAuthStore } from '../stores/user'
import { Home, LayoutGrid, PlusCircle, Shuffle, User } from 'lucide-vue-next'



const route = useRoute()
const auth = useAuthStore()
</script>