<template>
  <!-- La sidebar est fixe, prend toute la hauteur, avec un fond un peu plus clair que le fond principal -->
  <aside class="w-72 h-full px-6 py-5 bg-[#181818] flex flex-col justify-between border-r border-gray-800">

      <!-- LOGO -->
    

    <!-- NAVIGATION HAUT -->
    <nav class="flex flex-col gap-2">
      <router-link to="/accueil" class="flex items-center gap-3 mb-4 px-1 pr-4 min-w-0">
        <img src="/logo/SpotifINTlogo.svg" alt="Logo Spotif'INT" class="w-11 h-11 shrink-0" />
        <h1 class="page-title page-title--sidebar whitespace-nowrap">Spotif<span class="text-blue-500 font-Inter">'INT</span></h1>
      </router-link>

      <router-link to="/accueil" class="flex items-center gap-4 p-2 rounded-lg transition-colors group" :class="route.path === '/accueil' ? 'text-white' : 'text-gray-400 hover:text-white'">
        <Home class="page-heading__icon page-heading__icon--sm transition-all" :class="route.path === '/accueil' ? 'stroke-[url(#spotifint-gradient)]' : 'stroke-gray-400 group-hover:stroke-white'" />
        <span class="font-bold text-sm" :class="route.path === '/accueil' ? 'text-white' : 'text-gray-400 group-hover:text-white'">Accueil</span>
      </router-link>

      <router-link to="/categories" class="flex items-center gap-4 p-2 rounded-lg transition-colors group" :class="route.path.startsWith('/categorie') ? 'text-white' : 'text-gray-400 hover:text-white'">
        <LayoutGrid class="page-heading__icon page-heading__icon--sm transition-all" :class="route.path.startsWith('/categorie') ? 'stroke-[url(#spotifint-gradient)]' : 'stroke-gray-400 group-hover:stroke-white'" />
        <span class="font-bold text-sm" :class="route.path.startsWith('/categorie') ? 'text-white' : 'text-gray-400 group-hover:text-white'">Catégories</span>
      </router-link>

      <router-link to="/ajouter" class="flex items-center gap-4 p-2 rounded-lg transition-colors group" :class="route.path === '/ajouter' ? 'text-white' : 'text-gray-400 hover:text-white'">
        <PlusCircle class="page-heading__icon page-heading__icon--sm transition-all" :class="route.path === '/ajouter' ? 'stroke-[url(#spotifint-gradient)]' : 'stroke-gray-400 group-hover:stroke-white'" />
        <span class="font-bold text-sm" :class="route.path === '/ajouter' ? 'text-white' : 'text-gray-400 group-hover:text-white'">Ajouter un son</span>
      </router-link>

      <router-link to="/aleatoire" class="flex items-center gap-4 p-2 rounded-lg transition-colors group" :class="route.path === '/aleatoire' ? 'text-white' : 'text-gray-400 hover:text-white'">
        <Shuffle class="page-heading__icon page-heading__icon--sm transition-all" :class="route.path === '/aleatoire' ? 'stroke-[url(#spotifint-gradient)]' : 'stroke-gray-400 group-hover:stroke-white'" />
        <span class="font-bold text-sm" :class="route.path === '/aleatoire' ? 'text-white' : 'text-gray-400 group-hover:text-white'">Aléatoire</span>
      </router-link>

      <router-link to="/profil" class="flex items-center gap-4 p-2 rounded-lg transition-colors group" 
        :class="route.path === '/profil' || route.path === '/moderation' || route.path.startsWith('/playlist') ? 'text-white' : 'text-gray-400 hover:text-white'">
        <User class="page-heading__icon page-heading__icon--sm transition-all" :class="route.path === '/profil' ? 'stroke-[url(#spotifint-gradient)]' : 'stroke-gray-400 group-hover:stroke-white'" />
        <span class="font-bold text-sm" :class="route.path === '/profil' ? 'text-white' : 'text-gray-400 group-hover:text-white'">Profil</span>
      </router-link>
    </nav>

    <div class="p-6 pb-8">
      <MiniPlayerDesktop v-if="musicStore.currentTrack" 
        :currentTrack="musicStore.currentTrack"  
      />
      
      <!-- "Coucou" seulement si pas de musique -->
      <div v-else class="pl-2">
        <p class="text-xs font-bold text-gray-400 mb-1 italic">Coucou</p>
        <h2 class="page-title page-title--hero">
          <!--{{ userStore.currentUser.prenom }}-->
           
        </h2>
      </div>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { useRoute } from 'vue-router'
import { musicState } from '../stores/musics' 
const musicStore = musicState()
import MiniPlayerDesktop from '../components/MiniPlayerDesktop.vue'
import { 
  Home, LayoutGrid, PlusCircle, 
  Shuffle, User, Play, Pause,
  SkipBack, SkipForward, Heart, 
  Eye, MoreVertical
} from 'lucide-vue-next'



const route = useRoute()
</script>