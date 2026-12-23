/**
 * Vues : seule une écoute complète d'un compte MiNET compte (voir backend/api/ecoutes.py).
 * - begin : la lecture démarre vraiment → le serveur note l'heure et donne un ticket ;
 * - finish : la musique arrive à la fin → le ticket est rendu, le serveur décide si la vue compte ;
 * - cancel : on passe à une autre musique avant la fin → le ticket est abandonné.
 * Le serveur vérifie lui-même le temps écoulé : sauter à la fin ne compte pas.
 */
import type { Musique } from '@/types'
import { apiFetch } from '@/utils/api'
import { useAuthStore } from '@/stores/user'

interface Listen {
  trackId: number
  ticket: Promise<string | null>
}

let current: Listen | null = null

async function requestTicket(trackId: number): Promise<string | null> {
  try {
    const res = await apiFetch(`/sons/${trackId}/ecoute`, { method: 'POST' })
    return res.ok ? (await res.json()).ticket : null
  } catch {
    return null // hors ligne : la lecture continue, la vue ne sera simplement pas comptée
  }
}

export function beginListen(track: Musique) {
  current = null
  if (!useAuthStore().isAuthenticated) return // sans compte : pas de vue
  current = { trackId: track.id, ticket: requestTicket(track.id) }
}

export function cancelListen() {
  current = null
}

/** Renvoie le nouveau nombre de vues si l'écoute a été comptée, sinon null. */
export async function finishListen(track: Musique): Promise<number | null> {
  const listen = current
  current = null
  if (!listen || listen.trackId !== track.id) return null
  const ticket = await listen.ticket
  if (!ticket) return null
  try {
    const res = await apiFetch(`/sons/${track.id}/ecoute/${encodeURIComponent(ticket)}/fin`, { method: 'POST' })
    if (!res.ok) return null
    const body: { comptee: boolean; vues: number } = await res.json()
    return body.comptee ? body.vues : null
  } catch {
    return null
  }
}
