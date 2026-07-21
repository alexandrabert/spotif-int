<template>
  <!-- La sidebar est fixe, prend toute la hauteur, avec un fond un peu plus clair que le fond principal -->
  <aside class="w-64 h-full p-5 bg-[#181818] flex flex-col justify-between border-r border-gray-800">

      <!-- LOGO -->
    

    <!-- NAVIGATION HAUT -->
    <nav class="flex flex-col gap-2 p-2">
      <router-link to="/accueil" class="flex items-center gap-3 mb-2">
        <img src="../../logo/SpotifINTlogo.svg" alt="Logo Spotif'INT" class="w-15 h-15" />
        <h1 class="text-xl font-quadrillon font-bold">Spotif<span class="text-blue-500">'INT</span></h1>
      </router-link>

      <router-link to="/accueil" class="flex items-center gap-4 p-2 rounded-lg transition-colors group" :class="route.path === '/' ? 'text-[#22CBEE]' : 'text-gray-400 hover:text-white'">
        <Home class="w-6 h-6 transition-all" :class="route.path === '/accueil' ? 'stroke-[url(#spotifint-gradient)]' : ''" />
        <span class="font-bold text-sm">Accueil</span>
      </router-link>

      <router-link to="/categories" class="flex items-center gap-4 p-2 rounded-lg transition-colors group" :class="route.path.startsWith('/categorie') ? 'text-[#22CBEE]' : 'text-gray-400 hover:text-white'">
        <LayoutGrid class="w-6 h-6 transition-all" :class="route.path.startsWith('/categorie') ? 'stroke-[url(#spotifint-gradient)]' : ''" />
        <span class="font-bold text-sm">Catégories</span>
      </router-link>

      <router-link to="/ajouter" class="flex items-center gap-4 p-2 rounded-lg transition-colors group" :class="route.path === '/ajouter' ? 'text-[#22CBEE]' : 'text-gray-400 hover:text-white'">
        <PlusCircle class="w-6 h-6 transition-all" :class="route.path === '/ajouter' ? 'stroke-[url(#spotifint-gradient)]' : ''" />
        <span class="font-bold text-sm">Ajouter un son</span>
      </router-link>

      <router-link to="/aleatoire" class="flex items-center gap-4 p-2 rounded-lg transition-colors group" :class="route.path === '/aleatoire' ? 'text-[#22CBEE]' : 'text-gray-400 hover:text-white'">
        <Shuffle class="w-6 h-6 transition-all" :class="route.path === '/aleatoire' ? 'stroke-[url(#spotifint-gradient)]' : ''" />
        <span class="font-bold text-sm">Aléatoire</span>
      </router-link>

      <router-link to="/profil" class="flex items-center gap-4 p-2 rounded-lg transition-colors group" 
        :class="route.path === '/profil' ? 'text-[#22CBEE]' : 'text-gray-400 hover:text-white'">
        <User class="w-6 h-6 transition-all" :class="route.path === '/profil' ? 'stroke-[url(#spotifint-gradient)]' : ''" />
        <span class="font-bold text-sm">Profil</span>
      </router-link>
    </nav>

    <div class="p-6 pb-8">
      <MiniPlayerDesktop v-if="musicStore.currentTrack" 
        :currentTrack="musicStore.currentTrack"  
      />
      
      <!-- "Coucou" seulement si pas de musique -->
      <div v-else class="pl-2">
        <p class="text-xs font-bold text-gray-400 mb-1 italic">Coucou</p>
        <h2 class="text-3xl font-bold text-white leading-tight">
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