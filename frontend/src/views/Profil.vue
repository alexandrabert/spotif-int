<!-- src/views/Profile.vue -->
<template>
  <div class="flex flex-col flex-justify-content-space-between min-h-[calc(105dvh-5rem)] md:mb-5 p-8 relative ">

    <!-- En-tête du profil -->
    <div class="flex-1 my-5">
      <div class="text-center mb-10" v-if="currentUser">
        <p class="text-sm text-gray-400">Profil</p>
        <h1 class="page-title page-title--hero">{{ displayName }}</h1>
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
      <section class="">
        <div class="page-heading">
          <Disc3 class="page-heading__icon page-heading__icon--gradient" />
          <h2 class="page-title page-title--section">Playlists :</h2>
        </div>

        <!-- Grille des playlists -->
        <div class="flex gap-6 flex-columns flex-justify-content-space-evenly">
          <!-- On boucle sur les playlists du store -->
          <div 
            v-for="playlist in playlists" 
            :key="playlist.id"
            class="flex flex-col items-center gap-2 cursor-pointer w-28"
            @click="router.push(`/playlist/${encodeURIComponent(getPlaylistName(playlist))}`)"
          >
            <!-- Cas spécial pour "Titres likés" -->
            <div 
              v-if="getPlaylistName(playlist) === 'Titres likés'"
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
            <span class="font-semibold text-sm">{{ getPlaylistName(playlist) }}</span>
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
import { Heart as HeartIcon, Disc3, ShieldCheck } from 'lucide-vue-next'
import FooterInfo from '../components/FooterInfo.vue'
import { computed, onMounted, ref } from 'vue'
import { apihost } from '@/utils/api'
import { useAuthStore } from '../stores/user'

interface ProfileUser {
  prenom?: string
  nom?: string
  user?: string
  admin?: boolean
}

interface ProfilePlaylist {
  id: number
  nom?: string
  name?: string
  cover?: string
}

const router = useRouter()
const authStore = useAuthStore()

const playlists = ref<ProfilePlaylist[]>([])
const currentUser = ref<ProfileUser | null>({
  prenom: 'Alexandra',
  nom: 'BERT',
  admin: true,
  user: 'Alexandra BERT',
})

const displayName = computed(() => {
  if (currentUser.value?.user) return currentUser.value.user
  const firstName = currentUser.value?.prenom?.trim() || ''
  const lastName = currentUser.value?.nom?.trim() || ''
  return [firstName, lastName].filter(Boolean).join(' ') || 'Alexandra BERT'
})

function getPlaylistName(playlist: ProfilePlaylist) {
  return playlist.nom || playlist.name || 'Playlist'
}

async function fetchPlaylists() {
  const fallbackPlaylists: ProfilePlaylist[] = []
  playlists.value = fallbackPlaylists

  try {
    const response = await fetch(`${apihost}/playlists/list`)
    if (!response.ok) throw new Error('Erreur réseau')

    const data = await response.json()
    const normalized = Array.isArray(data) ? data : (data.playlists ?? data.items ?? [])

    if (normalized.length > 0) {
      playlists.value = normalized.map((playlist: any) => ({
        id: playlist.id,
        nom: playlist.nom || playlist.name,
        name: playlist.name || playlist.nom,
        cover: playlist.cover,
      }))
    }
  } catch (error) {
    console.error('Impossible de charger les playlists :', error)
  }
}

async function fetchCurrentUser() {
  const profile = authStore.user as Partial<ProfileUser> | null
  const fallbackUser: ProfileUser = {
    prenom: profile?.prenom || 'Alexandra',
    nom: profile?.nom || 'BERT',
    admin: profile?.admin ?? true,
    user: `${profile?.prenom || 'Alexandra'} ${profile?.nom || 'BERT'}`,
  }

  currentUser.value = fallbackUser

  try {
    const response = await fetch(`${apihost}/users/current`)
    if (!response.ok) throw new Error('Erreur réseau')

    const data = await response.json()

    currentUser.value = {
      prenom: data.prenom || data.first_name || data.firstName || fallbackUser.prenom,
      nom: data.nom || data.last_name || data.lastName || fallbackUser.nom,
      user: data.user || data.username || data.email || fallbackUser.user,
      admin: data.admin ?? data.is_admin ?? fallbackUser.admin,
    }
  } catch (error) {
    console.error("Impossible de charger l'utilisateur courant :", error)
  }
}

onMounted(() => {
  fetchPlaylists()
  fetchCurrentUser()
})
</script>