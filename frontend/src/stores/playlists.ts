import { defineStore } from 'pinia'
import { ref } from 'vue'
import { apiFetch } from '@/utils/api'

export interface PlaylistSummary {
  id: number
  nom: string
  nb_sons: number
  cover: string | null
  /** Pochettes des 4 premières musiques (mosaïque) */
  covers: string[]
  contient?: boolean | null
}

export const PLAYLIST_NAME_MAX = 60

/** Message lisible à partir d'une réponse d'erreur de l'API. */
export async function apiErrorMessage(res: Response): Promise<string> {
  try {
    const body = await res.json()
    if (typeof body.detail === 'string') return body.detail
    // Erreur de validation FastAPI : [{ msg: "Value error, Donne un nom..." }]
    const msg = body.detail?.[0]?.msg
    if (typeof msg === 'string') return msg.replace(/^Value error, /, '')
  } catch {
    /* réponse non JSON */
  }
  if (res.status === 401) return 'Ta session a expiré : reconnecte-toi.'
  return `Erreur ${res.status}, réessaie plus tard.`
}

async function send(path: string, method: string, body?: unknown): Promise<PlaylistSummary | null> {
  const res = await apiFetch(path, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  })
  if (!res.ok) throw new Error(await apiErrorMessage(res))
  return res.status === 204 ? null : res.json()
}

export const usePlaylistStore = defineStore('playlists', () => {
  // Playlists de l'utilisateur ; `contient` concerne le dernier son demandé à load(sonId)
  const playlists = ref<PlaylistSummary[]>([])

  function upsert(playlist: PlaylistSummary) {
    const index = playlists.value.findIndex((p) => p.id === playlist.id)
    if (index >= 0) playlists.value[index] = playlist
    else playlists.value.unshift(playlist)
  }

  async function load(sonId?: number) {
    const res = await apiFetch(sonId ? `/playlists/list?son_id=${sonId}` : '/playlists/list')
    if (!res.ok) throw new Error(await apiErrorMessage(res))
    playlists.value = await res.json()
  }

  async function create(nom: string) {
    const playlist = (await send('/playlists', 'POST', { nom }))!
    upsert(playlist)
    return playlist
  }

  async function rename(id: number, nom: string) {
    const playlist = (await send(`/playlists/${id}`, 'PATCH', { nom }))!
    upsert(playlist)
    return playlist
  }

  async function remove(id: number) {
    await send(`/playlists/${id}`, 'DELETE')
    playlists.value = playlists.value.filter((p) => p.id !== id)
  }

  /** Ajoute le son s'il n'y est pas, le retire sinon. */
  async function toggleSong(playlistId: number, sonId: number) {
    const playlist = playlists.value.find((p) => p.id === playlistId)
    const method = playlist?.contient ? 'DELETE' : 'PUT'
    upsert((await send(`/playlists/${playlistId}/sons/${sonId}`, method))!)
  }

  async function addSong(playlistId: number, sonId: number) {
    upsert((await send(`/playlists/${playlistId}/sons/${sonId}`, 'PUT'))!)
  }

  return { playlists, load, create, rename, remove, toggleSong, addSong }
})
