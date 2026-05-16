<!-- Footer / Mentions légales (Fixé en bas) -->
<template>
    <footer class="mt-12 mt-auto flex flex-col items-center">
      <!-- Logo Custom Spotif'INT v2.0 -->
      <div class="flex items-end gap-1 mb-6">
        <img src="/logo/SpotifINTlogo.svg" alt="Logo Spotif'INT" class="w-9 h-9 object-contain -mb-1" />
        <span class="text-xl font-bold tracking-widest text-white">Spotif<span class="font-rez font-bold text-blue-500">'INT</span></span>
        <span class="text-[10px] text-gray-500 font-mono mb-1 ml-1">v2.0</span>
      </div>

      <!-- Ligne de séparation -->
      <div class="w-full h-px bg-gray-800 mb-4"></div>

      <!-- Infos & Réseaux Sociaux -->
      <div class="flex justify-between items-end w-full px-2">
        <div class="flex flex-col text-[10px] text-gray-500 leading-tight">
          <a href="https://minet.net" target="_blank" rel="noopener noreferrer" class="underline hover:text-gray-300">minet.net</a>
          <span>© 2026. Tout droit réservé</span>
          <span>Créé par : Néréide | Alexandra BERT</span>
        </div>
        
        <!-- Icônes des réseaux sociaux -->
        <div class="flex gap-3 text-gray-500">
          <YoutubeIcon class="w-4 h-4 cursor-pointer hover:text-white" />
          <FacebookIcon class="w-4 h-4 cursor-pointer hover:text-white" />
          <TwitterIcon class="w-4 h-4 cursor-pointer hover:text-white" />
          <LinkedinIcon class="w-4 h-4 cursor-pointer hover:text-white" />
          <InstagramIcon class="w-4 h-4 cursor-pointer hover:text-white" />
        </div>
      </div>
    </footer>

</template>


<script setup lang="ts">

import { useMusicStore } from '../stores/musicStore'
import { useRouter } from 'vue-router'

import { 
  Music as MusicIcon,
  Youtube as YoutubeIcon,
  Facebook as FacebookIcon,
  Twitter as TwitterIcon,
  Linkedin as LinkedinIcon,
  Instagram as InstagramIcon
} from 'lucide-vue-next'


const store = useMusicStore()
const router = useRouter()
</script>