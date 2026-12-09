<!-- src/components/CardSquare.vue -->
<template>
  <div 
    @click="$emit('click')"
    class="flex flex-col items-center gap-2 cursor-pointer group w-full"
  >
    <!-- Le carré principal -->
    <div 
      :class="[
        'w-full aspect-square rounded-xl overflow-hidden flex items-center justify-center transition-all shadow-lg',
        variant === 'category' ? 'bg-[#D9D9D9]' : 'bg-gris-fonce',
        variant === 'liked' ? 'bg-gradient-to-br from-bleu to-bleu-clair' : ''
      ]"
    >
      <!-- Cas 1 : Image de couverture -->
      <img 
        v-if="imageUrl" 
        :src="imageUrl" 
        class="w-full h-full object-cover" 
      />

      <!-- Cas 2 : Icône (pour les titres likés par ex) -->
      <slot name="icon"></slot>

      <!-- Cas 3 : Texte au centre (pour les catégories) -->
      <span v-if="variant === 'category'" class="text-black font-bold txt-l px-2 text-center leading-tight">
        {{ title }}
      </span>
    </div>

    <!-- Libellé sous la carte (pour les playlists) -->
    <span 
      v-if="variant !== 'category'" 
      class="font-bold txt-s text-white truncate w-full text-center"
    >
      {{ title }}
    </span>
  </div>
</template>

<script setup lang="ts">
// Définition des propriétés du composant
defineProps<{
  title: string;
  imageUrl?: string;
  variant?: 'playlist' | 'category' | 'liked';
}>();

// Définition de l'événement de clic
defineEmits(['click']);
</script>