// Sens du dernier changement de son (suivant / précédent), pour animer la pochette dans le bon sens
import { ref, watch } from 'vue'
import { musicState } from '@/stores/musics'

export function useTrackDirection() {
  const store = musicState()
  const direction = ref<'next' | 'prev'>('next')
  watch(
    () => [store.currentTrack?.id, store.queueIndex] as const,
    ([, index], [, previousIndex]) => {
      direction.value = previousIndex !== undefined && index < previousIndex ? 'prev' : 'next'
    },
  )
  return direction
}
