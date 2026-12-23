/** Statut d'une musique dans la modération : texte et pastille de couleur. */
import { StatutMusique } from '@/types'

export const STATUS_TEXT: Record<string, string> = {
  [StatutMusique.VALIDEE]: 'en ligne',
  [StatutMusique.MASQUEE]: 'masquée',
  [StatutMusique.EN_ATTENTE]: 'en attente',
  [StatutMusique.REFUSEE]: 'refusée',
}

export const STATUS_DOT: Record<string, string> = {
  [StatutMusique.VALIDEE]: 'bg-vert',
  [StatutMusique.MASQUEE]: 'bg-gris',
  [StatutMusique.EN_ATTENTE]: 'bg-orange',
  [StatutMusique.REFUSEE]: 'bg-rouge',
}
