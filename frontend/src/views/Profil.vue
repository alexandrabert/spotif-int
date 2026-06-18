<!-- src/views/Profile.vue -->
<template>
  <div class="flex flex-col flex-justify-content-space-between min-h-[calc(105dvh-5rem)] md:mb-5 p-8 relative ">

    <!-- En-tête du profil -->
    <div class="flex-1">
      <div class="text-center mb-10" v-if="currentUser">
        <p class="text-sm text-gray-400">Profil</p>
        <h1 class="text-3xl font-bold">{{ currentUser?.user }}</h1>
        <p class="mt-1 font-bold" :class="currentUser.admin ? 'text-blue-500' : 'text-gray-300'">
          {{ currentUser.admin ? 'Administrateur' : 'Utilisateur.trice' }}
        </p>
      </div>
      
      <div v-if="currentUser?.admin" class="mb-8 px-4 w-max-[100px] ">
        <button 
          @click="router.push('/moderation')"
          class="w-full bg-gradient-to-br from-[#2566EB] to-[#4FA3F3] text-white font-bold py-3 rounded-xl shadow-lg flex items-center justify-center gap-2 transition-transform active:scale-95"
        >
          <ShieldCheck class="w-5 h-5" />
          Accéder à la Modération
        </button>
      </div>

      <!-- Section des Playlists -->
      <section class="m-5">
        <div class="flex items-center gap-3 mb-6">
          <Disc3 class="w-7 h-7 stroke-[url(#spotifint-gradient)]" />
          <h2 class="text-2xl font-bold">Playlists :</h2>
        </div>

        <!-- Grille des playlists -->
        <div class="flex gap-6 flex-columns flex-justify-content-space-evenly">
          <!-- On boucle sur les playlists du store -->
          <div 
            v-for="playlist in playlists" 
            :key="playlist.id"
            class="flex flex-col items-center gap-2 cursor-pointer w-28"
            @click="router.push(`/playlist/${playlist.nom}`)"
          >
            <!-- Cas spécial pour "Titres likés" -->
            <div 
              v-if="playlist.nom === 'Titres likés'"
              class="w-full aspect-square rounded-xl bg-gradient-to-br from-[#2566EB] to-[#4FA3F3] flex items-center justify-center"
            >
              <HeartIcon class="w-11 h-11 md:w-14 md:h-14 text-white" />
            </div>

            <!-- Cas général pour les autres playlists -->
            <img 
              v-else
              class="w-full aspect-square rounded-xl object-cover bg-[#282828]"
            />
            
            <!-- Nom de la playlist -->
            <span class="font-semibold text-sm">{{ playlist.nom }}</span>
          </div>
        </div>

      </section>
    </div>
    
    <div class=" flex-1 mt-15 mb:mt-30">
      <FooterInfo />
    </div>
    
  </div>

</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { PlayCircle as PlayCircleIcon, Heart as HeartIcon, Disc3, ChevronRight, ShieldCheck} from 'lucide-vue-next'
import FooterInfo from '../components/FooterInfo.vue'
import { ref, onMounted } from 'vue'
import type { Playlist, User } from '../types'
import {apihost} from '@/utils/api'
import { useAuthStore } from '@/stores/user'
const userStore = useAuthStore()

const router = useRouter()

const playlists = ref<Playlist[]>([])
const currentUser = ref<User>()

async function fetchPlaylists() {
  try {
    const response = await fetch(`${apihost}/playlists/list`)
    if (!response.ok) throw new Error('Erreur réseau')
    
    const data = await response.json()
    playlists.value = data
    console.log("Playlists chargées :", playlists.value)
  } catch (error) {
    console.error("Impossible de charger les playlists :", error)
  }
}

async function fetchCurrentUser() {
  try {
    const response = await fetch(`${apihost}/users/current`)
    if (!response.ok) throw new Error('Erreur réseau')
    
    const data = await response.json()
    currentUser.value = data
    console.log("Utilisateur courant :", currentUser.value)
  } catch (error) {
    console.error("Impossible de charger l'utilisateur courant :", error)
  }
}
onMounted(() => {
  fetchPlaylists()
  fetchCurrentUser()
})
</script>