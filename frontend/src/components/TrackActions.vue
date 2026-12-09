<!-- Bouton « ⋮ » d'une ligne de musique : lire après, ajouter à une playlist ou signaler -->
<template>
  <button
    type="button"
    class="p-2 -mx-1 rounded-full text-gris-clair"
    :aria-label="`Options pour ${track.titre}`"
    aria-haspopup="dialog"
    @click.stop="isOpen = true"
  >
    <EllipsisVertical class="w-5 h-5" />
  </button>

  <BottomSheet :open="isOpen" :label="`Options pour ${track.titre}`" @close="isOpen = false">
    <header class="flex items-center gap-3 px-5 pt-4 pb-3 border-b border-white/5">
      <img :src="mediaUrl(track.cover) || '/logos/inconnu.svg'" alt="" class="w-12 h-12 rounded-xl object-cover bg-black/30" />
      <p class="min-w-0 flex-1 font-bold truncate">{{ track.titre }}</p>
    </header>
    <ul class="p-2 pb-4">
      <li v-if="!isCurrent">
        <button type="button" class="w-full flex items-center gap-3 px-3 py-3 rounded-xl text-left font-bold txt-m" @click="playAfter">
          <ListEnd class="w-5 h-5" /> Lire après
        </button>
      </li>
      <li>
        <button type="button" class="w-full flex items-center gap-3 px-3 py-3 rounded-xl text-left font-bold txt-m" @click="openFrom(playlistMenu)">
          <ListPlus class="w-5 h-5" /> Ajouter à une playlist
        </button>
      </li>
      <li>
        <button type="button" class="w-full flex items-center gap-3 px-3 py-3 rounded-xl text-left font-bold txt-m" @click="openFrom(reportMenu)">
          <Flag class="w-5 h-5" /> Signaler la musique
        </button>
      </li>
    </ul>
  </BottomSheet>

  <TrackMenu ref="playlistMenu" :track="track" :trigger="false" />
  <ReportButton ref="reportMenu" :track="track" :trigger="false" />
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { EllipsisVertical, Flag, ListEnd, ListPlus } from 'lucide-vue-next'
import type { Musique } from '@/types'
import { mediaUrl } from '@/utils/api'
import BottomSheet from '@/components/ui/BottomSheet.vue'
import TrackMenu from './TrackMenu.vue'
import ReportButton from './ReportButton.vue'
import { musicState } from '@/stores/musics'

const props = defineProps<{ track: Musique }>()
const musicStore = musicState()
const isCurrent = computed(() => musicStore.currentTrack?.id === props.track.id)

const isOpen = ref(false)
const playlistMenu = ref<InstanceType<typeof TrackMenu> | null>(null)
const reportMenu = ref<InstanceType<typeof ReportButton> | null>(null)

// Passe juste après la musique en cours (ou démarre si rien ne joue)
function playAfter() {
  musicStore.playAfter(props.track)
  isOpen.value = false
}

// Le menu se ferme, puis le panneau choisi s'ouvre à sa place
function openFrom(target: { open: () => unknown } | null) {
  isOpen.value = false
  window.setTimeout(() => target?.open(), 180)
}
</script>
