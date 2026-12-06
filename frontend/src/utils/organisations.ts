import type { Organisation } from '@/types'
import { apihost } from '@/utils/api'

/**
 * Cache des organisations : chaque organisation n'est demandée qu'une seule fois
 * à l'API, même si 20 cartes de sons l'affichent en même temps.
 * (On garde la promesse, donc les appels simultanés partagent la même requête.)
 */
const cache = new Map<number, Promise<Organisation>>()

export function getOrganisation(id: number): Promise<Organisation> {
  let pending = cache.get(id)
  if (!pending) {
    pending = fetch(`${apihost}/organisations/${id}`).then((response) => {
      if (!response.ok) throw new Error(`Organisation ${id} introuvable (${response.status})`)
      return response.json() as Promise<Organisation>
    })
    // En cas d'erreur, on retire du cache pour pouvoir réessayer plus tard
    pending.catch(() => cache.delete(id))
    cache.set(id, pending)
  }
  return pending
}
