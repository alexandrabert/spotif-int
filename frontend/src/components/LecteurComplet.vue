<!-- src/components/LecteurComplet.vue : lecteur plein écran (mobile), d'après public/Player.png -->
<template>
  <!-- Comme le calque de modération : on le ferme en le faisant glisser vers le bas -->
  <div
    class="vt-player fixed inset-0 z-[100] bg-fond text-white flex flex-col px-6 pt-8 pb-10 h-[100dvh] overflow-hidden touch-none select-none"
    :style="dragStyle"
    v-on="handlers"
    @dragstart.prevent
  >
    <!-- Fond : la cover floutée, à 15 % -->
    <Transition name="bg-fade">
      <img :key="coverSrc" :src="coverSrc" alt="" aria-hidden="true" class="player-bg" />
    </Transition>

    <!-- En-tête : réduire + lien vers la vidéo -->
    <header class="relative flex items-center justify-center h-12 mb-6">
      <button
        @click="musicStore.closeFullScreen()"
        class="absolute left-0 p-2 -ml-2"
        aria-label="Réduire le lecteur"
      >
        <ChevronDown class="w-8 h-8 text-white" />
      </button>
      <a
        v-if="currentTrack.lien_ext"
        :href="currentTrack.lien_ext"
        target="_blank"
        rel="noopener noreferrer"
        class="flex items-center gap-2 bg-white text-black transition-colors rounded-full pl-1.5 pr-3 py-1 txt-xs font-bold"
      >
        <span class="bg-rouge rounded-xl px-1.5 py-0.5"><Play class="w-3 h-3 text-white fill-current" /></span>
        {{ externalLinkLabel(currentTrack.lien_ext) }}
      </a>
    </header>

    <!-- Pochette : glisse dans le sens du changement de son -->
    <div class="vt-cover relative w-full aspect-square">
      <Transition :name="direction === 'next' ? 'cover-next' : 'cover-prev'">
        <div
          :key="currentTrack.id"
          class="absolute inset-0 rounded-xl overflow-hidden transition-transform duration-500 ease-out"
          :class="musicStore.isPlaying ? 'scale-100' : 'scale-[0.94]'"
        >
          <img :src="coverSrc" alt="" class="w-full h-full object-cover" />
        </div>
      </Transition>
    </div>

    <!-- Titre, auteur, vues -->
    <Transition name="text-fade" mode="out-in">
      <div :key="currentTrack.id" class="flex flex-col gap-1 mt-8 min-w-0">
        <h2 class="vt-title txt-xl font-bold text-white truncate">{{ currentTrack.titre }}</h2>
        <p class="vt-artist txt-m text-gris-clair truncate">Par {{ orgName }}</p>
        <p class="flex items-center gap-1.5 txt-s text-gris-clair">
          {{ currentTrack.vues }} <Eye class="w-4 h-4" aria-label="vues" />
        </p>
      </div>
    </Transition>

    <!-- Actions : répéter, liker, ajouter à une playlist, signaler -->
    <div class="flex justify-end gap-3 mt-3">
      <button
        type="button"
        class="action-btn"
        :class="musicStore.repeatMode !== 'off' ? 'text-bleu-clair' : 'text-white'"
        :aria-label="REPEAT_LABELS[musicStore.repeatMode]"
        :title="REPEAT_LABELS[musicStore.repeatMode]"
        @click="musicStore.cycleRepeat()"
      >
        <Repeat1 v-if="musicStore.repeatMode === 'one'" class="w-5 h-5" />
        <Repeat v-else class="w-5 h-5" />
      </button>
      <button
        type="button"
        class="action-btn"
        :aria-pressed="liked"
        :aria-label="liked ? 'Retirer des musiques likées' : 'Ajouter aux musiques likées'"
        @click="likeStore.toggleLike(currentTrack)"
      >
        <Heart class="w-5 h-5 transition-transform duration-200" :class="liked ? 'fill-bleu-clair text-bleu-clair scale-110' : 'text-white'" />
      </button>
      <TrackMenu :track="currentTrack" :icon="ListPlus" label="Ajouter à une playlist" button-class="action-btn text-white" icon-class="w-5 h-5" />
      <ReportButton :track="currentTrack" button-class="action-btn text-white" icon-class="w-5 h-5" />
    </div>

    <!-- Message si le son ne peut pas être lu -->
    <p v-if="musicStore.playbackError" class="txt-xs text-orange mt-3" role="status">{{ musicStore.playbackError }}</p>

    <!-- Barre de progression -->
    <div class="mt-6" data-no-drag>
      <AudioProgressBar
        variant="white"
        :currentTime="musicStore.currentTime"
        :duration="musicStore.duration"
        :progress="musicStore.progress"
        @seek="musicStore.seek"
      />
    </div>

    <!-- Contrôles -->
    <div class="flex items-center justify-center gap-14 mt-4">
      <button
        @click="musicStore.playPreviousTrack()"
        :disabled="!musicStore.hasPreviousTrack"
        :class="musicStore.hasPreviousTrack ? 'text-white' : 'text-gris-clair'"
        class="transition-all "
        aria-label="Musique précédente"
      >
        <SkipBack class="w-8 h-8 fill-current" />
      </button>

      <button
        @click="musicStore.togglePlayButton(musicStore.currentTrack)"
        class="vt-play w-16 h-16 rounded-full flex items-center justify-center bg-gradient-to-r from-bleu to-bleu-clair shadow-lg shadow-bleu/20 transition-transform "
        :aria-label="musicStore.isPlaying ? 'Pause' : 'Lecture'"
      >
        <Transition name="icon-pop" mode="out-in">
          <Pause v-if="musicStore.isPlaying" class="w-8 h-8 text-white fill-current" />
          <Play v-else class="w-8 h-8 text-white fill-current ml-1" />
        </Transition>
      </button>

      <button
        @click="musicStore.playNextTrack()"
        :disabled="!musicStore.hasNextTrack"
        :class="musicStore.hasNextTrack ? 'text-white' : 'text-gris-clair'"
        class="vt-next transition-all "
        aria-label="Musique suivante"
      >
        <SkipForward class="w-8 h-8 fill-current" />
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { ChevronDown, Play, Pause, Eye, SkipBack, SkipForward, Repeat, Repeat1, Heart, ListPlus } from 'lucide-vue-next'
import { mediaUrl } from '@/utils/api'
import { getOrganisation } from '@/utils/organisations'
import { externalLinkLabel } from '@/utils/links'
import { useTrackDirection } from '@/utils/trackTransition'
import { useDragToClose } from '@/utils/dragToClose'
import AudioProgressBar from '@/components/audioProgressBar.vue'
import TrackMenu from '@/components/TrackMenu.vue'
import ReportButton from '@/components/ReportButton.vue'
import type { Musique } from '@/types'
import { musicState } from '../stores/musics'
import { musicLikeStore } from '../stores/likes'

const musicStore = musicState()
const likeStore = musicLikeStore()

const props = defineProps<{
  currentTrack: Musique
}>()

const REPEAT_LABELS = {
  off: 'Répéter : désactivé',
  all: 'Répéter toute la liste',
  one: 'Répéter cette musique',
} as const

const coverSrc = computed(() => mediaUrl(props.currentTrack.cover) || '/logos/inconnu.svg')
const liked = computed(() => likeStore.isLiked(props.currentTrack.id))
const direction = useTrackDirection()

// Glisser vers le bas : le lecteur suit le doigt, puis se replie dans le mini-lecteur
const { offset, dragging, handlers } = useDragToClose(() => musicStore.closeFullScreen())
const dragStyle = computed(() => {
  if (!offset.value) return undefined
  return {
    transform: `translateY(${offset.value}px)`,
    transition: dragging.value ? 'none' : 'transform 0.25s ease-out',
    borderRadius: '2rem 2rem 0 0',
  }
})

// Le nom suit le son en cours
const orgName = ref('')
watch(
  () => props.currentTrack.organisation_id,
  async (orgId) => {
    try {
      orgName.value = (await getOrganisation(orgId)).nom
    } catch {
      orgName.value = 'Inconnu'
    }
  },
  { immediate: true },
)
</script>

<style scoped>
.player-bg {
  position: absolute;
  inset: 0;
  z-index: -1;
  width: 100%;
  height: 100%;
  object-fit: cover;
  opacity: 0.15;
  filter: blur(40px);
  transform: scale(1.25); /* le flou ne laisse pas de bord clair */
  pointer-events: none;
}
.bg-fade-enter-active,
.bg-fade-leave-active {
  transition: opacity 0.5s ease;
}
.bg-fade-leave-active {
  position: absolute;
}
.bg-fade-enter-from,
.bg-fade-leave-to {
  opacity: 0;
}
/* Boutons carrés de la maquette (répéter, like, playlist, signaler) */
:deep(.action-btn) {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 2.75rem;
  height: 2.75rem;
  border-radius: 0.75rem;
  background: #2a2a2a;
  transition: background-color 0.15s, transform 0.15s;
}
:deep(.action-btn:hover) {
  background: #333;
}
:deep(.action-btn:active) {
  transform: scale(0.92);
}
</style>
