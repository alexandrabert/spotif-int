import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Musique } from '@/types'
import { apiFetch } from '@/utils/api'
import { useAuthStore } from './user'

interface LikeState {
  liked: boolean
  likes: number
}

export const musicLikeStore = defineStore('musicLike', () => {
  // Sons likés par l'utilisateur connecté (= sa playlist « Titres likés »)
  const likedTrackIds = ref(new Set<number>())
  // Compteurs renvoyés par le serveur : le même son peut être affiché par plusieurs composants
  const likeCounts = ref<Record<number, number>>({})
  const pending = new Set<number>()

  const isLiked = (trackId: number) => likedTrackIds.value.has(trackId)
  const likeCount = (track: Musique) => likeCounts.value[track.id] ?? track.liked ?? 0

  async function load() {
    try {
      const res = await apiFetch('/users/me/likes')
      const tracks: Musique[] = res.ok ? await res.json() : []
      likedTrackIds.value = new Set(tracks.map((t) => t.id))
    } catch (error) {
      console.error('Impossible de charger tes likes :', error)
    }
  }

  async function toggleLike(track: Musique) {
    const auth = useAuthStore()
    if (!auth.isAuthenticated) {
      auth.login(window.location.pathname)
      return
    }
    if (pending.has(track.id)) return // double-clic pendant l'envoi
    pending.add(track.id)

    const wasLiked = isLiked(track.id)
    const previousCount = likeCount(track)
    // Affichage immédiat, annulé si le serveur refuse
    setState(track.id, { liked: !wasLiked, likes: Math.max(0, previousCount + (wasLiked ? -1 : 1)) })

    try {
      const res = await apiFetch(`/sons/${track.id}/like`, { method: wasLiked ? 'DELETE' : 'PUT' })
      if (!res.ok) throw new Error(`Erreur ${res.status}`)
      setState(track.id, await res.json())
    } catch (error) {
      console.error('Like non enregistré :', error)
      setState(track.id, { liked: wasLiked, likes: previousCount })
    } finally {
      pending.delete(track.id)
    }
  }

  function setState(trackId: number, state: LikeState) {
    if (state.liked) likedTrackIds.value.add(trackId)
    else likedTrackIds.value.delete(trackId)
    likeCounts.value[trackId] = state.likes
  }

  return { likedTrackIds, isLiked, likeCount, load, toggleLike }
})
