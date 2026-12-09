<!--
  Logos Spotif'INT (dossier public/logo) :
    full  : icône + texte  -> LogoSpotifINTFull_blanc.svg / _noir.svg
    icon  : icône seule    -> LogoSpotifINTIcon.svg
    texte : texte seul     -> LogoSpotifINTTexte_blanc.svg / _noir.svg
    badge : badge          -> LogoSpotifINTBadge_blanc.svg / _noir.svg
  Tant qu'un fichier manque, l'ancien logo équivalent est affiché.
-->
<template>
  <img :src="src" :alt="alt" @error="useFallback" />
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'

type Variant = 'full' | 'icon' | 'texte' | 'badge'
const props = withDefaults(defineProps<{ variant?: Variant; tone?: 'blanc' | 'noir'; alt?: string }>(), {
  variant: 'full',
  tone: 'blanc',
  alt: "Spotif'INT",
})

const FILES: Record<Variant, (tone: string) => string> = {
  full: (tone) => `/logo/LogoSpotifINTFull_${tone}.svg`,
  icon: () => '/logo/LogoSpotifINTIcon.svg',
  texte: (tone) => `/logo/LogoSpotifINTTexte_${tone}.svg`,
  badge: (tone) => `/logo/LogoSpotifINTBadge_${tone}.svg`,
}
// Anciens fichiers, en attendant les nouveaux
const FALLBACKS: Record<Variant, (tone: string) => string> = {
  full: (tone) => (tone === 'noir' ? '/logo/SpotifINTlogoTextDark.svg' : '/logo/SpotifINTlogoTextBlanc.svg'),
  icon: () => '/logo/SpotifINTlogo.svg',
  texte: (tone) => (tone === 'noir' ? '/logo/TexteLogoNoir.svg' : '/logo/TexteLogoBlanc.svg'),
  badge: () => '/logo/SpotifINTlogo.svg',
}

const failed = ref(false)
watch(() => [props.variant, props.tone], () => (failed.value = false))
const src = computed(() => (failed.value ? FALLBACKS : FILES)[props.variant](props.tone))

function useFallback() {
  failed.value = true
}
</script>
