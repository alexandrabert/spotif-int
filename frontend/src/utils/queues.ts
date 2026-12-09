// Files de lecture construites par les pages
import type { Musique } from '@/types'

/** Lancée depuis une vedette : cette vedette, les autres vedettes, puis les derniers ajouts (sans doublon). */
export function vedetteQueue(start: Musique, vedettes: Musique[], recent: Musique[]): Musique[] {
  const ids = new Set(vedettes.map((track) => track.id))
  return [
    start,
    ...vedettes.filter((track) => track.id !== start.id),
    ...recent.filter((track) => !ids.has(track.id) && track.id !== start.id),
  ]
}
