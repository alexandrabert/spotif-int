<!-- src/views/admin/Moderation.vue -->
<template>
  <div class="p-8 pb-24 md:m-5">
    <header class="flex items-center gap-3 mb-8">
      <ShieldCheckIcon class="w-8 h-8 stroke-[url(#spotifint-gradient)]" />
      <h1 class="text-2xl font-bold text-white">Modération</h1>
    </header>

    <!-- SECTION 1 : DASHBOARD (Statistiques) -->
    <div class="grid grid-cols-2 gap-4 mb-8">
      <div class="bg-[#1e1e1e] p-4 rounded-xl border border-orange-500/30">
        <span class="text-3xl font-bold text-orange-400">{{ tracksEnAttente }}</span>
        <p class="text-[10px] uppercase text-gray-400 font-bold mt-1">À valider</p>
      </div>
      <div class="bg-[#1e1e1e] p-4 rounded-xl border border-gray-700">
        <span class="text-3xl font-bold text-white">{{ store.mockTracks.length }}</span>
        <p class="text-[10px] uppercase text-gray-400 font-bold mt-1">Total Musiques</p>
      </div>
    </div>

    <!-- SECTION 2 : TOUTES LES MUSIQUES -->
    <section class="mb-10">
      <h2 class="text-lg font-bold mb-4">Catalogue complet</h2>
      <div class="flex flex-col gap-2">
        <div v-for="track in store.mockTracks" :key="track.id" class="flex items-center justify-between bg-[#1e1e1e] p-3 rounded-lg">
          
          <div class="flex flex-col truncate flex-1 pr-2">
            <div class="flex items-center gap-2">
              <div 
                class="w-2 h-2 rounded-full"
                :class="track.statut === 'validee' ? 'bg-green-500' : track.statut === 'en_attente' ? 'bg-orange-500' : 'bg-red-500'"
              ></div>
              <span class="font-bold text-sm truncate">{{ track.titre }}</span>
              <!-- Pastille de statut -->
            </div>
            <span class="text-xs text-gray-500">Par {{ store.getNomByOrgId(track.auteur) }}</span>
          </div>

          <button 
            @click="router.push(`/moderation/edit/${track.id}`)"
            class="bg-[#2a2a2a] p-2 rounded-lg text-blue-400 hover:bg-[#333]"
          >
            <EditIcon class="w-5 h-5" />
          </button>
        </div>
      </div>
    </section>

    <!-- SECTION 3 : ORGANISATIONS (Clubs/Assos) -->
    <section class="mb-10">
      <h2 class="text-lg font-bold mb-4">Clubs & Assos</h2>
      <div class="flex flex-col gap-2">
        <div v-for="org in store.organisations" :key="org.id" class="flex items-center justify-between bg-[#1e1e1e] p-3 rounded-lg">
          <div class="flex items-center gap-3">
            <img :src="org.logo" class="w-6 h-6 object-contain" />
            <span class="font-bold text-sm" :class="org.status=='cachée' ? 'text-gray-500 line-through' : 'text-white'">{{ org.nom }}</span>
          </div>
          <!-- Bouton Masquer/Afficher -->
          <button 
            @click="store.toggleOrganisationVisibility(org.id)"
            class="text-xs font-bold px-3 py-1.5 rounded"
            :class="org.status === 'cachée' ? 'bg-red-500/10 text-red-500' : 'bg-green-500/10 text-green-500'">
            {{ org.status === 'cachée' ? 'Masquée' : 'Affichée' }}
          </button>
        </div>
      </div>
    </section>

  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useMusicStore } from '../../stores/musicStore'
import { ShieldCheck as ShieldCheckIcon, Edit as EditIcon } from 'lucide-vue-next'

const store = useMusicStore()
const router = useRouter()

const tracksEnAttente = computed(() => store.mockTracks.filter(t => t.statut === 'en_attente').length)
</script>