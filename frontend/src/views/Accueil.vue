<template>
  <div class="p-8 md:p-12 pb-32 md:pb-12">
    
    <!-- Header Mobile uniquement -->
    <HomeHeader class="md:hidden" />

    <!-- GRILLE PRINCIPALE -->
    <div class="flex flex-col lg:grid lg:grid-cols-[2fr_1fr] gap-10 lg:gap-16">
      
      <!-- COLONNE GAUCHE (Derniers ajouts) -->
      <div class="order-2 lg:order-1">
        <!-- Recherche visible uniquement sur Desktop -->
        <!--<SearchBar placeholder="Chercher un titre" class="hidden lg:block mb-12" />-->

        <div class="flex items-center gap-3 mb-6">
          <PlayIcon class="w-7 h-7 stroke-[url(#spotifint-gradient)]" />
          <h2 class="text-2xl font-bold">Dernier ajout :</h2>
        </div>

        <div class="flex flex-col gap-4">
          <Musique 
            v-for="track in store.mockTracks" 
            :key="track.id" 
            :track="track" 
          />
        </div>
      </div>

      <!-- COLONNE DROITE (En Vedette) -->
      <div class="order-1 lg:order-2 flex flex-col items-center lg:items-start">
        
        <div class="flex items-center gap-3 mb-6 w-full lg:justify-start justify-left">
          <StarIcon class="w-7 h-7 stroke-[url(#spotifint-gradient)]" />
          <h2 class="text-2xl font-bold">En vedette :</h2>
        </div>

        <!-- CONTENEUR VEDETTES 
             Mobile : Côte à côte (flex-row)
             Desktop : L'un sous l'autre (lg:flex-col)
        -->
        <div class="flex flex-row lg:flex-col gap-3 lg:gap-6 w-full justify-center lg:justify-start">
          
          <div 
            v-for="v in store.allVedettes" 
            :key="v.id"
            @click="store.openAndPlayTrack(v)"
            class="relative w-full max-w-[100px] max-w-[290px] lg:max-w-[290px] aspect-square rounded-[1.5rem] lg:rounded-[2rem] overflow-hidden bg-[#1a1a1a] border border-gray-800 cursor-pointer group shadow-2xl transition-transform active:scale-100"
          >
            <!-- Image (Cover ou Logo) -->
            <img 
              :src="v.cover || store.getLogoById(v.auteur)" 
              class="w-full h-full transition-transform duration-700 group-hover:scale-100"
              :class="!v.cover ? 'p-8 lg:p-10 object-contain opacity-30' : 'object-cover opacity-60'"
            />
            
            <!-- Overlay Gradient -->
            <div class="absolute inset-0 bg-gradient-to-t from-black via-black/20 to-transparent"></div>

            <!-- Texte (Adapté à la taille réduite) -->
            <div class="absolute bottom-0 left-0 w-full p-4 lg:p-8 text-center lg:text-left">
              <p class="text-sm lg:text-2xl font-black text-white truncate drop-shadow-md">{{ v.titre }}</p>
              <p class="text-[#22CBEE] font-bold text-[10px] lg:text-base uppercase tracking-widest mt-0.5">
                {{ store.getNomByOrgId(v.auteur) }}
              </p>
            </div>
          </div>

        </div>
      </div>

    </div>
  </div>
</template>

<script setup lang="ts">
import { useMusicStore } from '../stores/musicStore'
import { Star as StarIcon, Play as PlayIcon } from 'lucide-vue-next'
import HomeHeader from '../components/HomeHeader.vue'
import SearchBar from '../components/SearchBar.vue'
import Musique from '../components/Musique.vue'

const store = useMusicStore()
</script>