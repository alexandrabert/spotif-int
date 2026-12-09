<!-- Footer / Mentions légales (Fixé en bas) -->
<template>
    <footer class="mt-12 mt-auto flex flex-col items-center">
      <!-- Logo Custom Spotif'INT v2.0 -->
      <div class="flex items-end gap-1 mb-6">
        <BrandLogo variant="icon" alt="" class="w-9 h-9 -mb-1" />
        <BrandLogo variant="texte" class="h-5 w-auto" />
        <span class="txt-xs text-gris-clair font-mono mb-1 ml-1">v2.0</span>
      </div>

      <!-- Ligne de séparation -->
      <div class="w-full h-px bg-gris-fonce mb-4"></div>

      <!-- Infos & Réseaux Sociaux -->
      <div class="flex justify-between items-center w-full px-2">
        <div class="flex flex-col txt-xs text-gris-clair leading-tight">
          <span>© 2026. Tout droit réservé</span>
          <span>Créé par : <br/> Néréide | Alexandra BERT <br/> (avec Claude)</span>
          <a href="https://minet.net" target="_blank" rel="noopener noreferrer" class="underline ">minet.net</a>
          
          
        </div>
        
        <!-- Icônes des réseaux sociaux -->
        <div class="flex gap-3 text-gris-clair">
          <a href="https://www.instagram.com/ubuntoutou_minet/" target="_blank" rel="noopener noreferrer">
            <Instagram class="w-4 h-4 cursor-pointer " />
          </a>
          <a href="https://www.facebook.com/profile.php?id=100006803717019" target="_blank" rel="noopener noreferrer">
            <Facebook class="w-4 h-4 cursor-pointer " />
          </a>
          <a href="https://www.linkedin.com/company/479783/admin/dashboard/" target="_blank" rel="noopener noreferrer">
            <Linkedin class="w-4 h-4 cursor-pointer " />
          </a>
        
        </div>
      </div>
    </footer>

</template>


<script setup lang="ts">
import BrandLogo from './ui/BrandLogo.vue'

import { useRouter } from 'vue-router'

import { 
  Music as MusicIcon,
  Youtube,
  Facebook,
  Twitter,
  Linkedin,
  Instagram
} from 'lucide-vue-next'


const router = useRouter()
</script>