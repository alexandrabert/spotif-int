<template>
  <div 
    @click="$emit('click')"
    class="flex flex-col items-center gap-2 cursor-pointer group w-full"
  >
    <!-- Le carré principal -->
    <div 
      :class="[
        'w-full aspect-square rounded-2xl overflow-hidden flex flex-col items-center justify-center transition-all active:scale-100 shadow-lg relative',
        variant === 'category' ? 'bg-[#282828]' : '',
        variant === 'liked' ? 'bg-#spotifint-gradient' : ''
      ]"
    >
      <!-- LOGO / IMAGE -->
      <div class="flex-1 w-full flex items-center justify-center md:p-10 p-5">
        <img 
          v-if="imageUrl" 
          :src="imageUrl" 
          :class="[
            'w-full h-full transition-transform group-hover:scale-120',
            variant === 'category' ? 'object-contain' : 'object-cover'
          ]"
          @error="handleImageError" 
        />
        <!-- Slot pour l'icône coeur des titres likés -->
        <slot name="icon"></slot>
      </div>

      <!-- TEXTE À L'INTÉRIEUR (Optionnel, seulement si variant category) -->
      <!-- On le place en bas du carré de façon élégante 
      <div 
        v-if="variant === 'category'" 
        class="w-full bg-black/5 py-2 px-1 text-center border-t border-black/5"
      >
        <span class="text-black font-bold text-[13px] uppercase tracking-tighter">
          {{ title }}
        </span>
      </div>-->
    </div>

    <!-- TEXTE SOUS LA CARTE (Pour les Playlists) -->
    <span 
      v-if="variant !== 'category'" 
      class="font-semibold text-sm text-white truncate w-full text-center"
    >
      {{ title }}
    </span>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  title: string;
  imageUrl?: string;
  variant: 'playlist' | 'category' | 'liked';
}>();

defineEmits(['click']);

// En cas d'image cassée (les petits carrés blancs avec une montagne sur ta capture)
function handleImageError(e: Event) {
  const target = e.target as HTMLImageElement;
  target.src = '/logos/inconnu.png'; // Assure-toi d'avoir un logo par défaut
}
</script>